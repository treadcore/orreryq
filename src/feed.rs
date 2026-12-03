//! The queue's document as the window takes it: parsed once for each new answer, and a part the
//! newest answer is missing held from the last answer that had it.
//!
//! WHY THIS EXISTS (24 November, docs/navigation-lab-report.md). The Queue, the Results, the
//! Settings, the Projects and the Heat all draw from one document, treadcore-view.py's, which asks
//! the keeper for its status inside a timeout. The status read 314,978 job files and took 15 to 35
//! seconds against a timeout of 20, so about two answers in five came back with `"queue": null`;
//! and every page that reads the queue drew, for one answer, an entirely different screen (the
//! no-queue "Idle" screen, the same on all thirteen Results pages), the keeper's switch left every
//! header and the header's text slid right to fill its place, and Projects said "no queue; start
//! orrery with --queue". Then the next answer put it all back. That was the screen flipping by
//! itself, and the loading error, and they were one fault.
//!
//! THE RULE: AN ANSWER THAT KNOWS LESS DOES NOT ERASE ONE THAT KNEW MORE. A missing queue is held
//! from the last answer that had one, and the page says so in a line -- when it was read, how long
//! it has been held, and why the newest had none -- rather than redrawing itself as something else.
//! An answer that failed entirely keeps the whole last picture the same way. What a held picture
//! must never do is look current, so the line is the warning colour and the log says when it began
//! and ended. A real change is not hidden: a keeper that stops still answers its status, with the
//! queue in it and the state "stopped".
//!
//! AND ONCE, NOT TWELVE TIMES A SECOND. The document is about 2 MB and the loop parsed it on every
//! frame of every page that drew from it, which is the 50% of a core macOS reported for orrery on
//! 22 November (/Library/Logs/DiagnosticReports/orrery_2026-11-22-092146_users-iMac.cpu_resource.diag).
//! The thread numbers each answer it posts; the window parses an answer when its number is new.

use crate::training::Model;
use std::sync::{Arc, Mutex};
use std::time::Instant;

/// One answer, numbered by the thread that posted it.
#[derive(Debug, Default)]
pub struct Post {
    pub n: u64,
    pub text: String,
}

pub type Slot = Arc<Mutex<Post>>;

pub fn slot() -> Slot {
    Arc::new(Mutex::new(Post::default()))
}

/// The thread's half: the answer, and a new number for it.
pub fn post(slot: &Slot, text: String) {
    let mut p = slot.lock().unwrap_or_else(|e| e.into_inner());
    p.n += 1;
    p.text = text;
}

/// A picture older than the newest answer, and why.
#[derive(Debug, Clone)]
pub struct Held {
    /// The queue's own time ("at" in the answer it came from).
    pub read_at: String,
    /// What the newest answer said instead.
    pub why: String,
    pub since: Instant,
}

pub struct Feed {
    slot: Slot,
    seen: u64,
    source: String,
    pub model: Model,
    pub held: Option<Held>,
}

impl Feed {
    pub fn new(slot: Slot, source: &str) -> Feed {
        Feed { slot, seen: 0, source: source.to_string(), model: Model::parse("", source), held: None }
    }

    /// Take the newest answer if there is one. Returns a line for the log when holding began or
    /// ended.
    pub fn refresh(&mut self) -> Option<String> {
        let text = {
            let p = self.slot.lock().unwrap_or_else(|e| e.into_inner());
            if p.n == self.seen {
                return None;
            }
            self.seen = p.n;
            p.text.clone()
        };
        let m = Model::parse(&text, &self.source);
        self.take(m)
    }

    /// The rule, on a parsed answer.
    pub fn take(&mut self, mut new: Model) -> Option<String> {
        let had_queue = self.model.queue.is_some();
        // Nothing good yet: whatever came is the best there is, its error included.
        if !had_queue && self.model.fleet.is_empty() {
            self.model = new;
            return None;
        }
        let began = self.held.is_none();
        let read_at = self.held.as_ref().map(|h| h.read_at.clone()).unwrap_or_else(|| self.model.at.clone());
        let since = self.held.as_ref().map(|h| h.since).unwrap_or_else(Instant::now);
        if !new.why.is_empty() {
            // The whole answer failed: the last picture stays, whole.
            self.held = Some(Held { read_at: read_at.clone(), why: new.why.clone(), since });
            return began.then(|| format!("held: the answer failed ({}); the pages keep the read of {}", new.why, read_at));
        }
        if new.queue.is_none() && had_queue {
            new.queue = self.model.queue.take();
            let why = if new.queue_why.is_empty() { "the newest answer had no queue".to_string() } else { new.queue_why.clone() };
            self.held = Some(Held { read_at: read_at.clone(), why: why.clone(), since });
            self.model = new;
            return began.then(|| format!("held: {}; the pages keep the queue of {}", why, read_at));
        }
        let ended = self.held.take().map(|h| format!("the queue answered again at {}, after {} s held", new.at, h.since.elapsed().as_secs()));
        self.model = new;
        ended
    }

    /// The number of the newest answer taken: a reader that derives something from the model
    /// (the keeper's lamp) derives it again when this changes.
    pub fn taken(&self) -> u64 {
        self.seen
    }

    /// The line a page shows while it holds, or nothing.
    pub fn held_line(&self) -> String {
        match &self.held {
            Some(h) => format!(
                "Held: the queue as read at {}, {} s ago. The newest answer had none: {}.",
                if h.read_at.is_empty() { "the last good answer" } else { &h.read_at },
                h.since.elapsed().as_secs(),
                h.why
            ),
            None => String::new(),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn doc(at: &str, queue: bool, why: &str) -> String {
        let q = if queue { r#"{"state": "running, adding", "keeper": {"alive": true}, "counts": {}}"# } else { "null" };
        format!(r#"{{"fleet": "grove", "at": "{}", "queue": {}, "queue_why": "{}", "machines": []}}"#, at, q, why)
    }

    #[test]
    fn an_answer_without_its_queue_keeps_the_last_queue_and_says_why() {
        let s = slot();
        let mut f = Feed::new(s.clone(), "test");
        post(&s, doc("10:00:00", true, ""));
        assert_eq!(f.refresh(), None);
        assert!(f.model.queue.is_some());
        post(&s, doc("10:00:40", false, "fleet-queue.py status did not answer in 60 s"));
        let said = f.refresh().expect("holding is logged when it begins");
        assert!(said.contains("did not answer") && said.contains("10:00:00"), "{}", said);
        assert!(f.model.queue.is_some(), "the page drew the no-queue screen for one answer: the flip");
        assert_eq!(f.model.at, "10:00:40", "the rest of the answer is still the newest");
        assert!(f.held_line().contains("10:00:00"), "{}", f.held_line());
        // A second answer without one: still held, from the same read, not logged again.
        post(&s, doc("10:01:20", false, "fleet-queue.py status did not answer in 60 s"));
        assert_eq!(f.refresh(), None);
        assert!(f.held_line().contains("10:00:00"));
        // Its queue back: the hold ends, and says so.
        post(&s, doc("10:02:00", true, ""));
        assert!(f.refresh().expect("the end is logged").contains("10:02:00"));
        assert!(f.held.is_none() && f.held_line().is_empty());
    }

    #[test]
    fn an_answer_that_failed_whole_keeps_the_whole_picture() {
        let s = slot();
        let mut f = Feed::new(s.clone(), "test");
        post(&s, doc("10:00:00", true, ""));
        f.refresh();
        post(&s, r#"{"error": "treadcore-view.py: Traceback"}"#.to_string());
        assert!(f.refresh().is_some());
        assert_eq!(f.model.at, "10:00:00");
        assert!(f.model.why.is_empty(), "the error replaced the page");
        assert!(f.held_line().contains("Traceback"));
    }

    #[test]
    fn before_any_good_answer_an_error_is_shown_as_it_was() {
        let s = slot();
        let mut f = Feed::new(s.clone(), "test");
        assert!(!f.model.why.is_empty(), "the first frame says it is asking");
        post(&s, r#"{"error": "no such queue"}"#.to_string());
        f.refresh();
        assert!(f.model.why.contains("no such queue"));
        assert!(f.held.is_none());
    }

    #[test]
    fn the_same_answer_is_parsed_once() {
        let s = slot();
        let mut f = Feed::new(s.clone(), "test");
        post(&s, doc("10:00:00", true, ""));
        f.refresh();
        // Nothing new posted: refresh does not touch the model, however many frames ask.
        f.model.fleet = "touched".into();
        for _ in 0..12 {
            f.refresh();
        }
        assert_eq!(f.model.fleet, "touched");
    }
}
