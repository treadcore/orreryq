//! Queue, Dashboard: what wants a hand, and the last day in a strip a machine (Paul, 14 December
//! 2026: "The Raspberry Pis, a series of computers, don't support power off and on and wake-on-LAN.
//! Add a way to disallow wake-on-LAN and powering off; instead show an icon asking the user to
//! please turn off or on certain devices. Perhaps a dashboard that shows a summary of the timeline,
//! and these types of user confirmations").
//!
//! The document is `tools/dashboard.py`'s, and every figure in it is another tool's: the asks are
//! the heat hold's (a machine marked `switch hand` is sent no power-off and no packet; the hold
//! asks a person, and ends the ask itself when it sees the machine gone or back), the flags are
//! the keeper's, the strips are the Timeline's own day. THE PAGE DRAWS AND ASKS NOTHING OF ITS
//! OWN: it has one button, Acknowledge, which is the Flags page's.
//!
//! AN ASK IS A PICTURE BEFORE IT IS A SENTENCE. The power mark, a ring broken by a bar, is drawn
//! large at the left of each ask: amber and dark inside for "switch it off", green and lit for
//! "switch it on". The words beside it are the two that matter and the machine's name; the hold's
//! whole sentence is under them and in the tip. A person crossing the room should be able to read
//! which machine and which way from the door.
//!
//! A CONFIRMATION IS THE MACHINE'S, NOT A BUTTON'S. Nobody presses "done": the hold reads the
//! machine at its next look, and an ask that was answered goes from this page by itself. A button
//! here would be a second account of the same fact, and the first time it was pressed without the
//! switch the page would say a machine was off that was drawing sixty watts.
use crate::draw::{mix, Rgb};
use crate::font::{F10X20, F8X13};
use crate::json::Value;
use crate::training::{roster_lamp, roster_line, Roster};
use crate::ui::{rect, Rect, Ui};

fn s<'a>(v: &'a Value, k: &str) -> &'a str {
    v.get(k).and_then(|x| x.as_str()).unwrap_or("")
}

fn n(v: &Value, k: &str) -> f64 {
    v.get(k).and_then(|x| x.as_num()).unwrap_or(0.0)
}

fn list<'a>(v: &'a Value, k: &str) -> &'a [Value] {
    v.get(k).and_then(|x| x.as_array()).unwrap_or(&[])
}

/// How long ago, in the words the tools use.
pub fn ago(secs: f64) -> String {
    let x = secs.max(0.0) as i64;
    if x < 120 {
        format!("{} s", x)
    } else if x < 7200 {
        format!("{} min", x / 60)
    } else if x < 172_800 {
        format!("{:.1} h", x as f64 / 3600.0)
    } else {
        format!("{} days", x / 86_400)
    }
}

/// How many things on the page want a person: the asks, and the rows of flags (the Dashboard key's
/// count in the Queue's column).
pub fn wanting(doc: Option<&Value>) -> usize {
    doc.map(|d| list(d, "asks").len() + list(d, "wants").len()).unwrap_or(0)
}

/// Words broken to a width, in the small font.
fn wrap(text: &str, w: i32) -> Vec<String> {
    let mut out = Vec::new();
    let mut line = String::new();
    for word in text.split(' ') {
        let next = if line.is_empty() { word.to_string() } else { format!("{} {}", line, word) };
        if !line.is_empty() && F8X13.measure(&next) as i32 > w {
            out.push(std::mem::replace(&mut line, word.to_string()));
        } else {
            line = next;
        }
    }
    if !line.is_empty() {
        out.push(line);
    }
    out
}

/// The power mark: a ring broken at the top by a bar. `on` is lit inside, `off` dark.
fn power_mark(ui: &mut Ui, cx: i32, cy: i32, r: i32, c: Rgb, on: bool) {
    let t = ui.t;
    ui.c.disc(cx, cy, r, c);
    ui.c.disc(cx, cy, r - 4, if on { mix(t.base, c, 96) } else { t.base });
    // The break in the ring, and the bar through it.
    ui.c.rect(cx - 5, cy - r - 1, 11, r / 2 + 4, t.base);
    ui.c.rect(cx - 2, cy - r - 2, 5, r + 2, c);
}

/// One ask: the mark, the two words, the machine, and the hold's sentence. Returns its height.
fn draw_ask(ui: &mut Ui, at: Rect, a: &Value) -> i32 {
    let t = ui.t;
    let on = s(a, "what") == "on";
    let c = if on { t.up } else { t.warn };
    let h = 72;
    let tile = rect(at.x, at.y, at.w, h);
    ui.panel(tile, t.tile);
    ui.outline(tile, c);
    power_mark(ui, tile.x + 38, tile.y + h / 2 + 2, 22, c, on);
    let x = tile.x + 78;
    let verb = if on { "SWITCH ON" } else { "SWITCH OFF" };
    let after = ui.label(x, tile.y + 8, verb, &F10X20, c);
    ui.label(after + 12, tile.y + 8, s(a, "name"), &F10X20, t.ink);
    let facts = format!("asked {} ago  ·  about {:.0} W {}", ago(n(a, "age_s")), n(a, "w"), if on { "at work" } else { "doing nothing" });
    ui.label_right(tile.right() - 10, tile.y + 12, &facts, &F8X13, t.dim);
    let text = s(a, "text");
    for (i, line) in wrap(text, tile.w - 78 - 12).iter().take(2).enumerate() {
        ui.label(x, tile.y + 34 + i as i32 * (F8X13.height as i32 + 2), line, &F8X13, t.dim);
    }
    ui.tip(tile, || vec![format!("{} {}, asked at {}", verb, s(a, "name"), s(a, "at")), text.to_string(), "It ends by itself when the heat hold sees the machine gone, or back.".to_string()]);
    h
}

/// A machine's last 24 hours: a cell an hour, greener the more of the hour it worked, dark with a
/// rule through it where it was switched off.
fn draw_strip(ui: &mut Ui, x: i32, y: i32, cell: i32, h: i32, strip: &Value) {
    let t = ui.t;
    let busy = list(strip, "busy");
    let off = list(strip, "off");
    for (i, b) in busy.iter().enumerate() {
        let b = b.as_num().unwrap_or(0.0).clamp(0.0, 100.0);
        let o = off.get(i).and_then(|v| v.as_num()).unwrap_or(0.0);
        let cx = x + i as i32 * cell;
        if o >= 50.0 {
            ui.c.rect(cx, y, cell - 1, h, t.base);
            ui.c.hline(cx + 2, y + h / 2, cell - 5, t.line);
        } else {
            ui.c.rect(cx, y, cell - 1, h, mix(t.tile, t.up, (b * 2.55) as u8));
        }
    }
}

/// The page.
pub fn draw(ui: &mut Ui, at: Rect, doc: Option<&Value>, roster: &[Roster], operator: bool, ctl: &mut Option<String>) {
    let t = ui.t;
    let lh = F8X13.height as i32 + 4;
    let Some(d) = doc else {
        ui.label_in(at.x, at.y, at.w, "The dashboard's document has not come yet (tools/dashboard.py, in the next answer).", &F8X13, t.dim);
        return;
    };
    let mut y = at.y;
    for line in list(d, "say") {
        ui.label_in(at.x, y, at.w, line.as_str().unwrap_or(""), &F8X13, t.ink);
        y += lh;
    }
    y += 6;

    // ---- what wants a hand
    let asks = list(d, "asks");
    let wants = list(d, "wants");
    let head = if asks.is_empty() && wants.is_empty() { "Nothing wants a hand".to_string() } else { format!("What wants a hand: {}", asks.len() + wants.len()) };
    ui.label(at.x, y, &head, &F10X20, if asks.is_empty() && wants.is_empty() { t.up } else { t.ink });
    let hold = d.get("hold");
    let acting = hold.and_then(|h| h.get("acting")).and_then(|b| b.as_bool()).unwrap_or(false);
    let said = if acting { format!("the heat hold looked at {}", hold.map(|h| s(h, "last")).unwrap_or("")) } else { "the heat hold is not acting: it asks for nothing".to_string() };
    ui.label_right(at.right(), y + 5, &said, &F8X13, if acting { t.dim } else { t.warn });
    y += F10X20.height as i32 + 8;
    // Two asks to a row where there is room for both.
    let cols = if at.w >= 1100 && asks.len() > 1 { 2 } else { 1 };
    let cw = (at.w - (cols - 1) * 12) / cols;
    for row in asks.chunks(cols as usize) {
        let mut h = 0;
        for (i, a) in row.iter().enumerate() {
            h = draw_ask(ui, rect(at.x + i as i32 * (cw + 12), y, cw, 72), a);
        }
        y += h + 8;
    }
    let kw = F8X13.measure("candidate  ") as i32;
    for w in wants {
        if y + lh > at.bottom() - 120 {
            ui.label(at.x, y, "more on Results, Flags", &F8X13, t.dim);
            y += lh;
            break;
        }
        let bw = if operator { 110 } else { 0 };
        let kind = s(w, "kind");
        let like = n(w, "n") as i64;
        ui.c.disc(at.x + 6, y + 6, 6, t.alarm);
        ui.label(at.x + 4, y, "!", &F8X13, t.base);
        ui.label(at.x + 20, y, kind, &F8X13, t.alarm);
        let text = if like > 1 { format!("({} like it, the newest {} ago)  {}", like, ago(n(w, "age_s")), s(w, "text")) } else { format!("({} ago)  {}", ago(n(w, "age_s")), s(w, "text")) };
        ui.label_in(at.x + 20 + kw, y, at.w - 20 - kw - bw - 10, &text, &F8X13, t.ink);
        ui.tip(rect(at.x, y, at.w - bw - 6, lh), || vec![format!("{} flag at {}", kind, s(w, "at")), s(w, "text").to_string()]);
        if bw > 0 && ui.button(rect(at.right() - bw, y - 3, bw, lh), "Acknowledge", true) {
            *ctl = Some(format!("ack {} --by operator", s(w, "id")));
        }
        y += lh + 2;
    }
    let news = n(d, "news") as i64;
    if news > 0 {
        ui.label(at.x + 20, y, &format!("{} flag(s) of news (candidates, promotions) are on Results, Flags", news), &F8X13, t.dim);
        y += lh;
    }
    y += 10;

    // ---- the last 24 hours, a strip a machine
    ui.label(at.x, y, "The last 24 hours", &F10X20, t.ink);
    ui.label(at.x + F10X20.measure("The last 24 hours  ") as i32, y + 5, "a cell an hour, greener the more of it at work; a rule through a cell: switched off", &F8X13, t.dim);
    y += F10X20.height as i32 + 6;
    let strips = d.get("strips");
    let name_w = F8X13.measure("saskatchewan-2  ") as i32;
    let cell = 13;
    let sx = at.x + 18 + name_w;
    let after = sx + 24 * cell + 8;
    ui.label(sx, y, "24 h ago", &F8X13, t.dim);
    ui.label_right(sx + 24 * cell - 1, y, "now", &F8X13, t.dim);
    y += lh;
    for r in roster.iter().filter(|r| r.joined || !r.rest.is_empty()) {
        if y + lh > at.bottom() {
            break;
        }
        let (c, light) = roster_lamp(ui, r);
        ui.light(at.x + 6, y + 6, 5, light, c);
        ui.label(at.x + 18, y, &r.name, &F8X13, t.ink);
        let strip = strips.and_then(|z| z.get(&r.name));
        let mut x = after;
        if let Some(z) = strip {
            draw_strip(ui, sx, y, cell, lh - 3, z);
            x = ui.label(after, y, &format!("{:>3.0}%", n(z, "busy_pct")), &F8X13, t.ink) + 12;
        } else {
            ui.label(sx, y, "nothing on record for the day", &F8X13, t.dim);
            x += F8X13.measure("100%") as i32 + 12;
        }
        let line = roster_line(r);
        let colour = if !r.ask.is_empty() { t.warn } else if r.rest == "deaf" { t.alarm } else { t.dim };
        ui.label_in(x, y, at.right() - x, &line, &F8X13, colour);
        ui.tip(rect(at.x, y, at.w, lh), || vec![r.name.clone(), line.clone()]);
        y += lh;
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_count_on_the_key_is_the_asks_and_the_rows_of_flags() {
        let d = crate::json::parse(r#"{"asks": [{"name": "whitewolf", "what": "off"}], "wants": [{"id": "1-power", "n": 1}, {"id": "2-stranded", "n": 5}], "news": 3}"#).unwrap();
        assert_eq!(wanting(Some(&d)), 3);
        assert_eq!(wanting(None), 0);
        let none = crate::json::parse(r#"{"asks": [], "wants": []}"#).unwrap();
        assert_eq!(wanting(Some(&none)), 0);
    }

    #[test]
    fn how_long_ago_reads_as_the_tools_say_it() {
        assert_eq!(ago(45.0), "45 s");
        assert_eq!(ago(420.0), "7 min");
        assert_eq!(ago(3.0 * 3600.0), "3.0 h");
        assert_eq!(ago(3.0 * 86_400.0), "3 days");
        assert_eq!(ago(-5.0), "0 s");
    }

    #[test]
    fn a_sentence_is_broken_at_its_words() {
        let lines = wrap("Please switch off whitewolf: the heat hold has rested it and it still draws about 67 W doing nothing", 400);
        assert!(lines.len() >= 2 && lines.iter().all(|l| F8X13.measure(l) as i32 <= 400), "{:?}", lines);
        assert_eq!(lines.join(" "), "Please switch off whitewolf: the heat hold has rested it and it still draws about 67 W doing nothing");
    }
}
