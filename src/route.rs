//! Where the console is, how it got there, and the one rule for moving it.
//!
//! Paul, 24 November: "after a while. the screens flip ... Perhaps we need to rework the heiarchy
//! of tabs and pages. The buttons are strange. Can we crate a module of naviation, to fix
//! updating, observe the running logs of orrery. And make sure, that after updates and time ...
//! the screen changes without me clicking anything." docs/navigation-lab-report.md is the account;
//! this is the module it asked for. nav.rs still draws the strip, the column and the header; this
//! decides what they mean.
//!
//! ONE TABLE. Before this the hierarchy was written four times, and the four disagreed: nav.rs
//! said which views a chapter had, training.rs which page numbers, pipeline.rs which keys the
//! Queue's column showed from the Pipeline (Fleet, Runs and eight, where the Queue's own column
//! had Fleet, Runs, Heat and eight, so every key below Runs moved up a row under the pointer as
//! the view changed), and the menu guessed a chapter from a number ("6 | 7 => Settings, _ =>
//! Results", which sent Keeper's neighbours After a cut, Long run and Ranges to the Results).
//! `PAGES` is now the only list: a chapter's column is its rows, in their order, whichever view
//! draws it, and each page has exactly one home (Heat is Machines' and no longer the Queue's too).
//!
//! ONLY A PERSON MOVES THE CONSOLE. A move has a cause, `By`, and every cause is a hand: a tab, a
//! column key, a Command digit, a menu item, a link on a page, a notice pressed. There is no
//! variant for work that finished by itself, BECAUSE THERE IS NO SUCH MOVE: a recipe staged on a
//! thread used to throw the window to Sessions whenever its ssh came back, a minute after the
//! click and whatever the person was reading by then. It posts a `Notice` now, which waits in the
//! header until it is pressed or its page is visited.
//!
//! EVERY CHAPTER AND EVERY PAGE REMEMBERS. The Queue, the Results and the Settings shared one page
//! number, so reading Nets, looking at the Queue and coming back opened Candidates; and a chapter's
//! tab always opened its first page. A tab now opens the page its chapter last showed, a view
//! the page it last showed, and the place survives a restart (`store`), so an update that relaunches
//! the window opens it where it was rather than on the Queue.
//!
//! EVERY MOVE IS WRITTEN DOWN, with the time and the cause, in orrery's own log (stderr, which the
//! bundle sends to ~/Library/Logs/orrery.log). The next time the screen seems to move by itself the
//! log says what moved it -- or that nothing did, which is its own answer.

use crate::nav::{Chapter, View};
use std::path::PathBuf;

/// A page: a key in its chapter's column, and what draws it -- a view, and the view's own page
/// number (training.rs's numbers for the Queue, Results and Settings, the Pipeline's index for its
/// eight, 0 for a view with one page).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Page {
    pub chapter: Chapter,
    pub key: &'static str,
    pub view: View,
    pub n: usize,
}

impl Page {
    pub fn route(&self) -> Route {
        Route { view: self.view, n: self.n }
    }
}

const fn p(chapter: Chapter, key: &'static str, view: View, n: usize) -> Page {
    Page { chapter, key, view, n }
}

/// Every page of the console, chapter by chapter, each column top to bottom. The story's order
/// (nav.rs): a computer is added, given work, the work runs, what it found is read, anything can be
/// watched, the fleet commanded; then Settings, outside the story.
pub const PAGES: &[Page] = &[
    p(Chapter::Machines, "Machines", View::Machines, 0),
    p(Chapter::Machines, "Media", View::Media, 0),
    p(Chapter::Machines, "Storage", View::Storage, 0),
    p(Chapter::Machines, "Bench", View::Bench, 0),
    p(Chapter::Machines, "Firmware", View::Firmware, 0),
    p(Chapter::Machines, "Heat", View::Heat, 0),
    p(Chapter::Projects, "Projects", View::Projects, 0),
    p(Chapter::Queue, "Fleet", View::Queue, 0),
    // Under Fleet, not over it: the Queue still opens on Fleet, as it has, and the Dashboard's key
    // carries its count and an amber lamp wherever in the chapter a person is (14 December).
    p(Chapter::Queue, "Dashboard", View::Queue, 21),
    p(Chapter::Queue, "Runs", View::Queue, 1),
    p(Chapter::Queue, "Board", View::Pipeline, 0),
    p(Chapter::Queue, "Flow", View::Pipeline, 1),
    p(Chapter::Queue, "Timeline", View::Pipeline, 2),
    p(Chapter::Queue, "Queued", View::Pipeline, 3),
    p(Chapter::Queue, "Values", View::Pipeline, 4),
    p(Chapter::Queue, "Blame", View::Pipeline, 5),
    p(Chapter::Queue, "Lineup", View::Pipeline, 6),
    p(Chapter::Queue, "Hit Parade", View::Pipeline, 7),
    p(Chapter::Results, "Candidates", View::Results, 5),
    p(Chapter::Results, "Found", View::Results, 2),
    p(Chapter::Results, "Net", View::Results, 3),
    p(Chapter::Results, "Nets", View::Results, 13),
    p(Chapter::Results, "Growth", View::Results, 14),
    p(Chapter::Results, "Generations", View::Results, 18),
    p(Chapter::Results, "Lineage", View::Results, 20),
    p(Chapter::Results, "Recordings", View::Results, 15),
    p(Chapter::Results, "Montage", View::Results, 16),
    p(Chapter::Results, "Videos", View::Results, 17),
    p(Chapter::Results, "Algorhythm", View::Results, 8),
    p(Chapter::Results, "Personas", View::Results, 10),
    p(Chapter::Results, "Gauntlet", View::Results, 12),
    p(Chapter::Results, "Flags", View::Results, 4),
    p(Chapter::Watch, "Lab", View::Lab, 0),
    p(Chapter::Watch, "Sessions", View::Sessions, 0),
    p(Chapter::Fleet, "Orchestrate", View::Fleet, 0),
    p(Chapter::Fleet, "Chat", View::Chat, 0),
    // First in Settings (26 December): the getting-started list and the settings changed by hand, which
    // reads with no queue at all (setup.rs).
    p(Chapter::Settings, "Setup", View::Settings, 22),
    p(Chapter::Settings, "Keeper", View::Settings, 6),
    p(Chapter::Settings, "After a cut", View::Settings, 19),
    p(Chapter::Settings, "Long run", View::Settings, 9),
    p(Chapter::Settings, "Ranges", View::Settings, 11),
    p(Chapter::Settings, "Commits", View::Settings, 7),
];

/// A chapter's pages, its column top to bottom.
pub fn column(c: Chapter) -> Vec<&'static Page> {
    PAGES.iter().filter(|p| p.chapter == c).collect()
}

/// A view's own page numbers, in its column's order: what training.rs may draw for it.
pub fn numbers(v: View) -> Vec<usize> {
    PAGES.iter().filter(|p| p.view == v).map(|p| p.n).collect()
}

/// Where the console is: a view, and which of its pages.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Route {
    pub view: View,
    pub n: usize,
}

impl Default for Route {
    /// The Queue's Fleet page: what is happening now, which is what a person opening the window
    /// for the first time most often wants (nav::View's default says the same).
    fn default() -> Route {
        Route { view: View::default(), n: 0 }
    }
}

impl Route {
    pub fn page(&self) -> Option<&'static Page> {
        PAGES.iter().find(|p| p.view == self.view && p.n == self.n)
    }

    /// "Results › Nets": the chapter and the key, as a person would say where they are.
    pub fn name(&self) -> String {
        match self.page() {
            Some(p) => format!("{} \u{203a} {}", p.chapter.title(), p.key),
            None => format!("{} \u{203a} page {}", self.view.title(), self.n),
        }
    }

    /// "Results/Nets": the name the place is kept under between runs. Words, not numbers, so a
    /// page renumbered or a column reordered still finds its way back.
    pub fn key(&self) -> String {
        match self.page() {
            Some(p) => format!("{}/{}", p.chapter.title(), p.key),
            None => String::new(),
        }
    }

    pub fn from_key(k: &str) -> Option<Route> {
        let (c, key) = k.trim().split_once('/')?;
        PAGES.iter().find(|p| p.chapter.title() == c && p.key == key).map(|p| p.route())
    }
}

/// What a hand asked for: a page, a chapter (its last page), or a view (its last page).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Ask {
    To(Route),
    Chapter(Chapter),
    View(View),
}

/// What moved the console. Every variant is a person's hand; see the module's second paragraph
/// for the variant that is missing on purpose.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum By {
    /// A chapter's tab in the header strip.
    Tab,
    /// A page's key in the column.
    Key,
    /// Command (or Control) and a digit.
    Chord,
    /// The menu bar.
    Menu,
    /// A link or button on a page that names another page.
    Link,
    /// A notice in the header, pressed.
    Notice,
}

impl By {
    pub fn word(&self) -> &'static str {
        match self {
            By::Tab => "chapter tab",
            By::Key => "column key",
            By::Chord => "command digit",
            By::Menu => "menu",
            By::Link => "link on the page",
            By::Notice => "notice pressed",
        }
    }
}

/// Work that finished while the person was elsewhere, waiting in the header for a hand: what it
/// says, and the page pressing it opens.
#[derive(Debug, Clone, PartialEq)]
pub struct Notice {
    pub text: String,
    pub to: Route,
}

/// The console's place, its memory, and its record.
pub struct Navigator {
    here: Route,
    /// The page each view last showed.
    pages: Vec<(View, usize)>,
    /// The page each chapter last showed.
    last: Vec<(Chapter, Route)>,
    pub notice: Option<Notice>,
    /// Where the place is kept between runs; None in a frame, a test, the demo.
    store: Option<PathBuf>,
    /// Write each move to stderr (orrery.log in the bundle). Off in tests.
    log: bool,
    /// The newest moves, oldest first, as they were logged: for the tests and anyone who asks.
    pub moves: Vec<String>,
}

impl Navigator {
    /// A navigator at the default place, remembering nothing and writing nowhere.
    pub fn new() -> Navigator {
        Navigator { here: Route::default(), pages: Vec::new(), last: Vec::new(), notice: None, store: None, log: false, moves: Vec::new() }
    }

    /// The window's: kept in `store`, logged, and opened where the last run left it.
    pub fn kept(store: Option<PathBuf>) -> Navigator {
        let mut n = Navigator::new();
        n.log = true;
        let found = store.as_ref().and_then(|s| std::fs::read_to_string(s).ok()).and_then(|t| Route::from_key(&t));
        n.store = store;
        if let Some(r) = found {
            n.set(r);
        }
        n.say(format!("opened on {}{}", n.here.name(), if found.is_some() { ", where the last run left it" } else { "" }));
        n
    }

    #[cfg(test)]
    pub fn here(&self) -> Route {
        self.here
    }

    pub fn view(&self) -> View {
        self.here.view
    }

    /// The page `v` last showed, or its first.
    pub fn page(&self, v: View) -> usize {
        self.pages.iter().find(|(x, _)| *x == v).map(|(_, n)| *n).unwrap_or_else(|| numbers(v).first().copied().unwrap_or(0))
    }

    /// Where an ask leads. A chapter goes to the page it last showed; a view to the page it last
    /// showed; a page to itself.
    pub fn resolve(&self, ask: Ask) -> Route {
        match ask {
            Ask::To(r) => r,
            Ask::View(v) => Route { view: v, n: self.page(v) },
            Ask::Chapter(c) => self.last.iter().find(|(x, _)| *x == c).map(|(_, r)| *r).unwrap_or_else(|| column(c)[0].route()),
        }
    }

    /// Move, by a hand. Returns true when the console is somewhere else afterwards. Asking for the
    /// page already shown is not a move, and is not logged: a click on the lit key must not reset
    /// a half-typed field (nav::strip's rule, kept).
    pub fn go(&mut self, ask: Ask, by: By) -> bool {
        let to = self.resolve(ask);
        if to == self.here {
            return false;
        }
        let from = self.here;
        self.set(to);
        self.say(format!("move {} -> {} ({})", from.name(), to.name(), by.word()));
        if let Some(s) = &self.store {
            if let Some(dir) = s.parent() {
                let _ = std::fs::create_dir_all(dir);
            }
            let _ = std::fs::write(s, format!("{}\n", to.key()));
        }
        true
    }

    fn set(&mut self, to: Route) {
        self.here = to;
        self.pages.retain(|(v, _)| *v != to.view);
        self.pages.push((to.view, to.n));
        if let Some(p) = to.page() {
            self.last.retain(|(c, _)| *c != p.chapter);
            self.last.push((p.chapter, to));
        }
        if self.notice.as_ref().map(|n| n.to.view == to.view).unwrap_or(false) {
            self.notice = None;
        }
    }

    /// Work that finished: a notice, not a move. The newest replaces an older one.
    pub fn post(&mut self, n: Notice) {
        self.say(format!("notice: {} (waits for a hand: {})", n.text, n.to.name()));
        self.notice = Some(n);
    }

    /// A line in orrery's log, with the time.
    pub fn say(&mut self, line: String) {
        if self.log {
            eprintln!("orrery {} {}", stamp(), line);
        }
        self.moves.push(line);
        if self.moves.len() > 200 {
            self.moves.remove(0);
        }
    }
}

/// Where the place is kept: beside the app's other state on a Mac, in XDG's state directory
/// elsewhere.
pub fn store() -> Option<PathBuf> {
    let home = PathBuf::from(std::env::var_os("HOME")?);
    if cfg!(target_os = "macos") {
        return Some(home.join("Library/Application Support/Orrery/place"));
    }
    let base = std::env::var_os("XDG_STATE_HOME").map(PathBuf::from).unwrap_or_else(|| home.join(".local/state"));
    Some(base.join("orrery/place"))
}

#[repr(C)]
struct Tm {
    sec: i32,
    min: i32,
    hour: i32,
    mday: i32,
    mon: i32,
    year: i32,
    wday: i32,
    yday: i32,
    isdst: i32,
    gmtoff: i64,
    zone: *const std::os::raw::c_char,
}

extern "C" {
    // In the C library already on every machine orrery runs on (orrery-zero-dependencies: a
    // function declared, nothing fetched). The local zone is the log's reader's.
    fn localtime_r(t: *const i64, out: *mut Tm) -> *mut Tm;
}

/// "2026-11-24 10:42:13", local time: the log has had no times in it, which is why 138 lines of
/// "window open" could not say when any of them was.
pub fn stamp() -> String {
    let now = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_secs() as i64).unwrap_or(0);
    let mut tm = Tm { sec: 0, min: 0, hour: 0, mday: 0, mon: 0, year: 0, wday: 0, yday: 0, isdst: 0, gmtoff: 0, zone: std::ptr::null() };
    // SAFETY: both pointers are to locals that outlive the call; localtime_r writes only `tm`.
    let ok = unsafe { !localtime_r(&now, &mut tm).is_null() };
    if !ok {
        return format!("@{}", now);
    }
    format!("{:04}-{:02}-{:02} {:02}:{:02}:{:02}", tm.year + 1900, tm.mon + 1, tm.mday, tm.hour, tm.min, tm.sec)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_view_has_a_page_and_every_page_names_a_view_of_its_own_chapter() {
        for v in View::ALL {
            assert!(PAGES.iter().any(|p| p.view == *v), "{:?} has no page: nothing can click to it", v);
        }
        for p in PAGES {
            assert_eq!(p.view.chapter(), p.chapter, "{} is in {:?} but its view is {:?}'s", p.key, p.chapter, p.view.chapter());
        }
    }

    #[test]
    fn no_page_has_two_homes_and_no_key_is_said_twice_in_a_column() {
        for (i, a) in PAGES.iter().enumerate() {
            for b in &PAGES[i + 1..] {
                assert!(a.route() != b.route(), "{} and {} are the same page", a.key, b.key);
                assert!(!(a.chapter == b.chapter && a.key == b.key), "{:?} says {} twice", a.chapter, a.key);
            }
        }
    }

    #[test]
    fn the_queue_column_is_the_same_whichever_of_its_two_views_draws_it() {
        // The fault of 24 November: Fleet, Runs, Heat and eight on the Queue, Fleet, Runs and eight
        // on the Pipeline, so Board sat a row lower on one than the other.
        let keys: Vec<&str> = column(Chapter::Queue).iter().map(|p| p.key).collect();
        assert_eq!(keys, ["Fleet", "Dashboard", "Runs", "Board", "Flow", "Timeline", "Queued", "Values", "Blame", "Lineup", "Hit Parade"]);
        assert!(!keys.contains(&"Heat"), "Heat lives in Machines; a page in two chapters is a column that changes shape");
    }

    #[test]
    fn a_tab_opens_the_page_its_chapter_last_showed() {
        let mut n = Navigator::new();
        n.go(Ask::To(Route { view: View::Results, n: 13 }), By::Key);
        n.go(Ask::Chapter(Chapter::Queue), By::Tab);
        assert_eq!(n.here(), Route { view: View::Queue, n: 0 });
        n.go(Ask::Chapter(Chapter::Results), By::Tab);
        assert_eq!(n.here().name(), "Results \u{203a} Nets", "the Results forgot Nets for having visited the Queue");
    }

    #[test]
    fn the_queue_results_and_settings_each_keep_their_own_page() {
        let mut n = Navigator::new();
        n.go(Ask::To(Route { view: View::Settings, n: 7 }), By::Key);
        n.go(Ask::To(Route { view: View::Queue, n: 1 }), By::Key);
        n.go(Ask::To(Route { view: View::Results, n: 4 }), By::Key);
        assert_eq!(n.page(View::Settings), 7);
        assert_eq!(n.page(View::Queue), 1);
        assert_eq!(n.page(View::Results), 4);
        // A view never visited opens on its column's first page, not on another view's number.
        assert_eq!(Navigator::new().page(View::Results), 5);
    }

    #[test]
    fn asking_for_the_page_already_shown_is_not_a_move() {
        let mut n = Navigator::new();
        assert!(!n.go(Ask::View(View::Queue), By::Tab));
        assert!(n.moves.is_empty());
        assert!(n.go(Ask::View(View::Lab), By::Chord));
        assert_eq!(n.moves, vec!["move Queue \u{203a} Fleet -> Watch \u{203a} Lab (command digit)".to_string()]);
    }

    #[test]
    fn work_that_finishes_posts_a_notice_and_leaves_the_screen_where_it_is() {
        let mut n = Navigator::new();
        n.go(Ask::To(Route { view: View::Results, n: 18 }), By::Key);
        n.post(Notice { text: "boburner: its command is typed in its Sessions tile".into(), to: Route { view: View::Sessions, n: 0 } });
        assert_eq!(n.here().name(), "Results \u{203a} Generations");
        assert!(n.notice.is_some());
        // Arriving where the notice points, by any hand, puts it away.
        n.go(Ask::Chapter(Chapter::Watch), By::Tab);
        n.go(Ask::View(View::Sessions), By::Key);
        assert!(n.notice.is_none());
    }

    #[test]
    fn a_place_is_kept_by_its_words_and_a_place_that_no_longer_exists_opens_the_default() {
        for p in PAGES {
            assert_eq!(Route::from_key(&p.route().key()), Some(p.route()), "{} did not come back", p.key);
        }
        assert_eq!(Route::from_key("Queue/Heat"), None, "the Queue's Heat is gone; a place kept from before opens the default");
        let dir = std::env::temp_dir().join(format!("orrery-route-{}", std::process::id()));
        let f = dir.join("place");
        std::fs::create_dir_all(&dir).unwrap();
        std::fs::write(&f, "Queue/Heat\n").unwrap();
        let mut n = Navigator::kept(Some(f.clone()));
        n.log = false;
        assert_eq!(n.here(), Route::default());
        n.go(Ask::To(Route { view: View::Pipeline, n: 2 }), By::Key);
        assert_eq!(std::fs::read_to_string(&f).unwrap(), "Queue/Timeline\n");
        let again = Navigator::kept(Some(f));
        assert_eq!(again.here(), Route { view: View::Pipeline, n: 2 });
        let _ = std::fs::remove_dir_all(dir);
    }

    #[test]
    fn the_log_has_the_time_in_it() {
        let s = stamp();
        assert_eq!(s.len(), 19, "{}", s);
        assert!(s.starts_with("20") && &s[4..5] == "-" && &s[13..14] == ":", "{}", s);
    }
}
