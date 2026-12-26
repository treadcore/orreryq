//! Settings, Setup: the getting-started list, and the settings a person changes by hand.
//!
//! The document is `tools/queue-setup.py check`'s, handed over by treadcore-view.py as "setup": each step
//! of a working queue in order (the folder, config.json, the planners, plan.json, the machines answering,
//! the keeper, Parliament Chess), done or not, what was found and what to do. A step that a verb can do
//! carries it (`setup init`, `ensure`, `chess max +100`), and the page gives it a button; the verbs run as
//! `fleet-queue.py QUEUE VERB`, as every other control on these pages. docs/getting-started.md is the same
//! list in prose.
//!
//! WHY (Paul, 26 December 2026: "we need a getting started, or maybe even a GUI now that we have the
//! initialization conditions thought about"). A queue was made by hand from a two-month-old description,
//! and Parliament Chess's generation limit, which had stopped the chain quietly four times, could only be
//! changed inside a 10,000-line file. Here both are one press, and the page reads with no queue at all,
//! which is when it is needed most.

use crate::font::F8X13;
use crate::json::Value;
use crate::ui::{rect, Rect, Ui};

fn s<'a>(v: &'a Value, k: &str) -> &'a str {
    v.get(k).and_then(|x| x.as_str()).unwrap_or("")
}

fn n(v: &Value, k: &str) -> i64 {
    v.get(k).and_then(|x| x.as_num()).unwrap_or(0.0) as i64
}

fn b(v: &Value, k: &str) -> bool {
    v.get(k).and_then(|x| x.as_bool()).unwrap_or(false)
}

/// One step of the list, as the page draws it.
#[derive(Debug, Clone, PartialEq)]
pub struct Step {
    pub title: String,
    /// ok, todo, warn or bad.
    pub state: String,
    pub found: String,
    pub todo: String,
    /// The verb that does it, for `fleet-queue.py QUEUE VERB`, or empty.
    pub verb: String,
}

pub fn steps_of(doc: &Value) -> Vec<Step> {
    doc.get("steps")
        .and_then(|x| x.as_array())
        .unwrap_or(&[])
        .iter()
        .map(|v| Step { title: s(v, "title").into(), state: s(v, "state").into(), found: s(v, "found").into(), todo: s(v, "todo").into(), verb: s(v, "verb").into() })
        .collect()
}

/// The Setup key's lamp: 2 when a step is broken, 1 when one is left to do or to look at, 0 when ready.
pub fn level(doc: Option<&Value>) -> u8 {
    doc.map(|d| steps_of(d).iter().map(|x| match x.state.as_str() { "bad" => 2, "ok" => 0, _ => 1 }).max().unwrap_or(0)).unwrap_or(0)
}

/// What a step's button says: the verb in words.
pub fn verb_words(verb: &str) -> String {
    match verb {
        "setup init" => "Make the queue".into(),
        "ensure" => "Start the keeper".into(),
        v if v.starts_with("chess max +") => format!("Raise the limit by {}", &v["chess max +".len()..]),
        v => v.to_string(),
    }
}

/// Parliament Chess's limit buttons: raise by 100, by 500, or double; each a `chess max` verb.
pub fn chess_buttons(max: i64) -> Vec<(String, String)> {
    vec![
        ("+100".into(), "chess max +100".into()),
        ("+500".into(), "chess max +500".into()),
        ("Double".into(), format!("chess max {}", max.max(1) * 2)),
    ]
}

/// The page. `ctl` takes a verb for `fleet-queue.py QUEUE ...`; `said` is the last control's answer.
pub fn draw(ui: &mut Ui, at: Rect, doc: Option<&Value>, operator: bool, said: &str, ctl: &mut Option<String>) {
    let t = ui.t;
    let lh = F8X13.height as i32 + 3;
    let Some(doc) = doc else {
        ui.label_in(at.x, at.y, at.w, "No setup list yet: start orrery with --queue DIR (a folder for the queue; it need not exist yet).", &F8X13, t.dim);
        ui.label_in(at.x, at.y + lh, at.w, "docs/getting-started.md walks through it.", &F8X13, t.dim);
        return;
    };
    if !s(doc, "error").is_empty() {
        ui.label_in(at.x, at.y, at.w, s(doc, "error"), &F8X13, t.warn);
        return;
    }
    let side = 330.min(at.w / 3);
    let main_w = at.w - side - 20;
    let mut y = at.y;
    let head = if b(doc, "ready") { format!("{} is ready: every step is done.", s(doc, "queue")) } else { format!("{}: next, {}.", s(doc, "queue"), s(doc, "next")) };
    for l in crate::line::wrap(&head, &F8X13, main_w) {
        ui.label_in(at.x, y, main_w, &l, &F8X13, if b(doc, "ready") { t.up } else { t.ink });
        y += lh;
    }
    y += 8;

    // The steps, numbered: the lamp, the title, what was found; under it what to do and its button (once
    // a verb: a queue not made lacks its folder, config.json and plan.json, and one press makes all three).
    let mut shown: Vec<String> = Vec::new();
    for (i, st) in steps_of(doc).iter().enumerate() {
        if y + 2 * lh > at.bottom() - 3 * lh {
            break;
        }
        let c = match st.state.as_str() {
            "ok" => t.up,
            "bad" => t.alarm,
            _ => t.warn,
        };
        ui.c.disc(at.x + 6, y + lh / 2 - 1, 5, c);
        ui.label_in(at.x + 18, y, main_w - 18, &format!("{}. {}", i + 1, st.title), &F8X13, t.ink);
        y += lh;
        for l in crate::line::wrap(&st.found, &F8X13, main_w - 36) {
            ui.label_in(at.x + 36, y, main_w - 36, &l, &F8X13, t.dim);
            y += lh;
        }
        if !st.todo.is_empty() {
            let bw = if operator && !st.verb.is_empty() && !shown.contains(&st.verb) { 200 } else { 0 };
            shown.push(st.verb.clone());
            let mut ty = y;
            for l in crate::line::wrap(&format!("-> {}", st.todo), &F8X13, main_w - 36 - bw - 10) {
                ui.label_in(at.x + 36, ty, main_w - 36 - bw - 10, &l, &F8X13, if st.state == "ok" { t.dim } else { t.ink });
                ty += lh;
            }
            if bw > 0 {
                if ui.button(rect(at.x + main_w - bw, y - 2, bw, 24), &verb_words(&st.verb), true) {
                    *ctl = Some(st.verb.clone());
                }
                ty = ty.max(y + 26);
            }
            y = ty;
        }
        y += 8;
    }

    // The settings beside: Parliament Chess's limit with its buttons, and the keeper's switches.
    let x = at.right() - side;
    let mut y = at.y;
    let settings = doc.get("settings");
    ui.label_in(x, y, side, "Settings you change by hand", &F8X13, t.ink);
    y += lh + 4;
    if let Some(ch) = settings.and_then(|v| v.get("chess")) {
        ui.label_in(x, y, side, "Parliament Chess", &F8X13, t.ink);
        y += lh;
        let max = n(ch, "max");
        let words = format!(
            "{} of {} generations listed (to {}); {}{}",
            n(ch, "listed"),
            max,
            s(ch, "last"),
            if s(ch, "champion").is_empty() { "no champion yet".to_string() } else { format!("champion {}", s(ch, "champion")) },
            if b(ch, "stopped") { ". STOPPED at its limit" } else { "" }
        );
        for l in crate::line::wrap(&words, &F8X13, side) {
            ui.label_in(x, y, side, &l, &F8X13, if b(ch, "stopped") { t.warn } else { t.dim });
            y += lh;
        }
        if operator {
            let bs = chess_buttons(max);
            let bw = (side - 8 * (bs.len() as i32 - 1)) / bs.len() as i32;
            for (k, (label, verb)) in bs.iter().enumerate() {
                if ui.button(rect(x + k as i32 * (bw + 8), y + 2, bw, 24), label, true) {
                    *ctl = Some(verb.clone());
                }
            }
            y += 30;
            for l in crate::line::wrap("or any number: fleet-queue.py QUEUE chess max N", &F8X13, side) {
                ui.label_in(x, y, side, &l, &F8X13, t.dim);
                y += lh;
            }
        }
        y += 8;
    }
    if let Some(sv) = settings.filter(|v| v.get("auto").is_some()) {
        for (key, verb, what) in [
            ("auto", "auto", "Auto promotions (a found improvement goes to main by itself)"),
            ("rotation", "rotation", "Rotation (auto mode asks each kind of run in turn)"),
            ("auto_restart", "auto-restart", "Auto restart (a machine waiting for a boot restarts after its job)"),
        ] {
            let on = b(sv, key);
            let bw = if operator { 70 } else { 0 };
            let lines = crate::line::wrap(&format!("{}: {}", what, if on { "on" } else { "off" }), &F8X13, side - bw - 8);
            let top = y;
            for l in &lines {
                ui.label_in(x, y, side - bw - 8, l, &F8X13, t.dim);
                y += lh;
            }
            if operator && ui.button(rect(x + side - bw, top - 2, bw, 22), if on { "Turn off" } else { "Turn on" }, true) {
                *ctl = Some(format!("{} {}", verb, if on { "off" } else { "on" }));
            }
            y = y.max(top + 24) + 4;
        }
    }
    if !said.is_empty() {
        y += 6;
        for l in crate::line::wrap(said, &F8X13, side) {
            ui.label_in(x, y, side, &l, &F8X13, t.dim);
            y += lh;
        }
    }

    // The foot: where the examples and the guide are.
    let foot = format!("The examples: {}. The guide: {}. Source: tools/queue-setup.py check.", s(doc, "examples"), s(doc, "guide"));
    let lines = crate::line::wrap(&foot, &F8X13, at.w);
    let mut fy = at.bottom() - lines.len() as i32 * lh;
    for l in lines {
        ui.label_in(at.x, fy, at.w, &l, &F8X13, t.dim);
        fy += lh;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn doc() -> Value {
        crate::json::parse(
            r#"{"queue": "/q", "ready": false, "next": "The keeper runs", "steps": [
                {"id": "folder", "title": "The queue's folder", "state": "ok", "found": "/q", "todo": "", "verb": ""},
                {"id": "keeper", "title": "The keeper runs", "state": "todo", "found": "not running", "todo": "Start it", "verb": "ensure"},
                {"id": "chess", "title": "Parliament Chess", "state": "warn", "found": "40 of 40", "todo": "Raise", "verb": "chess max +100"}],
               "settings": {"auto": false, "rotation": true, "auto_restart": false, "chess": {"max": 40, "listed": 40, "stopped": true}}}"#,
        )
        .unwrap()
    }

    #[test]
    fn steps_read_in_order_with_their_verbs() {
        let st = steps_of(&doc());
        assert_eq!(st.len(), 3);
        assert_eq!(st[1].verb, "ensure");
        assert_eq!(verb_words(&st[1].verb), "Start the keeper");
        assert_eq!(verb_words(&st[2].verb), "Raise the limit by 100");
        assert_eq!(verb_words("setup init"), "Make the queue");
    }

    #[test]
    fn the_lamp_is_the_worst_step() {
        assert_eq!(level(Some(&doc())), 1);
        assert_eq!(level(None), 0);
        let bad = crate::json::parse(r#"{"steps": [{"state": "ok"}, {"state": "bad"}]}"#).unwrap();
        assert_eq!(level(Some(&bad)), 2);
        let ready = crate::json::parse(r#"{"steps": [{"state": "ok"}]}"#).unwrap();
        assert_eq!(level(Some(&ready)), 0);
    }

    #[test]
    fn chess_buttons_raise_or_double() {
        let bs = chess_buttons(1000);
        assert_eq!(bs[0].1, "chess max +100");
        assert_eq!(bs[1].1, "chess max +500");
        assert_eq!(bs[2], ("Double".to_string(), "chess max 2000".to_string()));
        assert_eq!(chess_buttons(0)[2].1, "chess max 2", "a limit of none doubles from one");
    }
}
