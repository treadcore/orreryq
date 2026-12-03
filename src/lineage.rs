//! Results, Lineage: every project's generations drawn the same way, a tab a kind of picture.
//!
//! Paul, 26 November: "We want to do all the analysis we do for generation of the grove to be also
//! applied to Parliament Chess, Crucible, and Treadcore. We want the generational videos, slideshow,
//! montage, recordings of all these. Create more descriptive screens showing all types of
//! visualizations, charts, net graphs, neural net activations and improvements, showing a color chart
//! of changes ... Also I want to see the b-tree state representation."
//!
//! ONE SHAPE OF DOCUMENT, THREE PROJECTS. The Generations page (generations.rs) is one lab report
//! drawn live, and its tabs know treadcore's line and crucible's ladder by name. This page knows no
//! project: it reads QUEUE/plan/lineage/PROJECT.json and draws whatever is there. A generation is an
//! id, a time, a value with its error, the bar it had to clear and whether it was kept. A change is a
//! row of numbers over named parts. A net is layers, activations and wires. So a fourth project is
//! a fourth document and no code, and a number a project does not keep is absent from the page
//! rather than drawn as a nought. tools/report/lineage.py writes the three (lineage_pc.py for
//! Parliament Chess from its nets and gauntlets, lineage_grove.py for treadcore's line and crucible's
//! milestones); the view asks for fresh copies when they are ten minutes old.
//!
//! THE TABS. Timeline: every generation's value and error against the value that means no better,
//! kept ones filled; under it each one's z against its own bar, and up to six secondary measures as
//! small charts on the same generations. Changes: the colour chart, a row a generation, a column a
//! named part, a cell how much that part moved from what the generation is read against (a block of
//! weights for a net, a dial for treadcore's brain, where the colour also says which way). Net: the
//! layers of the chosen generation as cells lit by their activations on the document's probe, the
//! strongest wires between them, and, switched, the same cells as the difference from the generation
//! it began from, which is the improvement a person can look at. Games (a project with a games file:
//! Parliament Chess): the chosen games replayed on a board, their turning points named. Tree (a
//! project with a tree file): the known space as an icicle, a branch entered by pressing it, its
//! styles named with their rules, and the table as its B-tree is stored. Films: every film of the
//! project with its length and the generations it tells; Open plays one in the machine's own player.
//!
//! A TAB A PROJECT HAS NO FILE FOR IS NOT DRAWN, rather than drawn empty: treadcore has no board to
//! replay and the strip does not offer one.
//!
//! THE PAGE DRAWS AND ASKS. It reads files the tools wrote; `lineage open|show PROJECT NAME` is a
//! verb of fleet-queue.py for a film already in the document, and nothing here renders, deletes or
//! decides.

use crate::draw::Rgb;
use crate::font::{Font, F6X10, F8X13};
use crate::json::Value;
use crate::ui::{rect, Rect, Ui};
use std::cell::RefCell;
use std::rc::Rc;
use std::time::{Instant, SystemTime};

pub const PROJECTS: [&str; 3] = ["treadcore", "crucible", "parliament-chess"];
pub const TABS: [&str; 6] = ["Timeline", "Changes", "Net", "Games", "Tree", "Films"];

/// What the page remembers between frames.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct State {
    pub project: usize,
    pub tab: usize,
    /// The generation chosen, by its id; every tab lights the same one.
    pub sel: Option<String>,
    /// Each tab's first row shown, and the Timeline's distance back from the newest.
    pub off: [usize; 6],
    pub back: usize,
    /// Net: draw the difference from what the generation is read against.
    pub compare: bool,
    /// Changes: each row coloured against its own largest cell, to see where a generation's change went.
    pub by_row: bool,
    /// Net: the generation its list last brought into view.
    pub brought: Option<String>,
    /// Games: the game, the ply, and the replay's clock.
    pub game: usize,
    pub ply: usize,
    pub play: bool,
    pub play_t0: Option<Instant>,
    pub play_from: usize,
    /// Tree: the branch entered, as child numbers from the root.
    pub path: Vec<usize>,
    pub film: usize,
}

fn s(v: &Value, k: &str) -> String {
    match v.get(k) {
        Some(Value::Str(x)) => x.clone(),
        Some(Value::Num(x)) => format!("{}", x),
        Some(Value::Bool(b)) => format!("{}", b),
        _ => String::new(),
    }
}
fn n(v: &Value, k: &str) -> Option<f64> {
    v.get(k).and_then(|x| x.as_num())
}
fn arr<'a>(v: &'a Value, k: &str) -> &'a [Value] {
    v.get(k).and_then(|x| x.as_array()).unwrap_or(&[])
}
fn flag(v: &Value, k: &str) -> bool {
    matches!(v.get(k), Some(Value::Bool(true)))
}
/// A row of numbers, an absent or null one kept as None: "not recorded" is not a nought.
fn nums(v: Option<&Value>) -> Vec<Option<f64>> {
    v.and_then(|x| x.as_array()).map(|a| a.iter().map(|x| x.as_num()).collect()).unwrap_or_default()
}

fn blend(a: Rgb, b: Rgb, t: f64) -> Rgb {
    let t = t.clamp(0.0, 1.0);
    let ch = |sh: u32| {
        let (x, y) = (((a >> sh) & 255) as f64, ((b >> sh) & 255) as f64);
        ((x + (y - x) * t) as u32) << sh
    };
    ch(16) | ch(8) | ch(0)
}
fn dark(ui: &Ui) -> bool {
    let b = ui.t.base;
    ((b >> 16) & 255) + ((b >> 8) & 255) + (b & 255) < 384
}
/// The two ends of every chart here: blue for less, held or against, orange for more or for.
fn cold(ui: &Ui) -> Rgb {
    if dark(ui) { 0x3987e5 } else { 0x1c5cab }
}
fn hot(ui: &Ui) -> Rgb {
    if dark(ui) { 0xe8742e } else { 0xc04a1c }
}
fn gold(ui: &Ui) -> Rgb {
    if dark(ui) { 0xf7d96f } else { 0x9a7400 }
}
/// A cell's colour: `v` in -1..1. One hue for a magnitude, two for a direction.
fn heat(ui: &Ui, v: f64, signed: bool) -> Rgb {
    let t = ui.t;
    // The faintest cell that is not nought must still be told from the tile, on black glass as on cream.
    let floor = if dark(ui) { 0.30 } else { 0.14 };
    if signed && v < 0.0 {
        blend(t.tile, cold(ui), floor + (1.0 - floor) * (-v).min(1.0))
    } else if signed {
        if v == 0.0 { t.tile } else { blend(t.tile, hot(ui), floor + (1.0 - floor) * v.min(1.0)) }
    } else if v <= 0.0 {
        t.tile
    } else {
        blend(t.tile, cold(ui), floor * 0.6 + (1.0 - floor * 0.6) * v.min(1.0))
    }
}
/// A cell with no number: it recedes, where the theme's panel (brushed metal) would shout.
fn nothing(ui: &Ui) -> Rgb {
    blend(ui.t.tile, ui.t.dim, 0.16)
}
/// The range a chart should span so that one wild value does not flatten the rest: the middle nine
/// tenths, widened by half their spread. A value outside is drawn at the edge with its number.
pub fn robust(vals: &[f64], must: f64) -> (f64, f64) {
    let mut v: Vec<f64> = vals.iter().copied().filter(|x| x.is_finite()).collect();
    if v.is_empty() {
        return (must - 1.0, must + 1.0);
    }
    v.sort_by(|a, b| a.partial_cmp(b).unwrap_or(std::cmp::Ordering::Equal));
    let q = |p: f64| v[((v.len() - 1) as f64 * p).round() as usize];
    let (a, b) = (q(0.05), q(0.95));
    let spread = (b - a).max(1e-9);
    let (lo, hi) = ((a - spread * 0.5).max(v[0]), (b + spread * 0.5).min(v[v.len() - 1]));
    (lo.min(must), hi.max(must))
}

/// A line one pixel wide.
fn thin(ui: &mut Ui, x0: i32, y0: i32, x1: i32, y1: i32, c: Rgb) {
    let (dx, dy) = ((x1 - x0).abs(), -(y1 - y0).abs());
    let (sx, sy) = (if x0 < x1 { 1 } else { -1 }, if y0 < y1 { 1 } else { -1 });
    let (mut x, mut y, mut e) = (x0, y0, dx + dy);
    for _ in 0..6000 {
        ui.c.set(x, y, c);
        if x == x1 && y == y1 {
            break;
        }
        let e2 = 2 * e;
        if e2 >= dy {
            e += dy;
            x += sx;
        }
        if e2 <= dx {
            e += dx;
            y += sy;
        }
    }
}

/// Words broken at spaces to a width; returns the y under the last line drawn.
fn wrap(ui: &mut Ui, x: i32, y: i32, w: i32, text: &str, font: &Font, c: Rgb, max_lines: usize) -> i32 {
    let per = (w.max(1) as usize / font.width.max(1)).max(8);
    let (mut line, mut y, mut lines) = (String::new(), y, 0usize);
    let step = font.height as i32 + 2;
    for word in text.split_whitespace() {
        if !line.is_empty() && line.chars().count() + 1 + word.chars().count() > per {
            if lines + 1 == max_lines {
                line.push_str(" ...");
                break;
            }
            ui.label_in(x, y, w, &line, font, c);
            y += step;
            lines += 1;
            line.clear();
        }
        if !line.is_empty() {
            line.push(' ');
        }
        line.push_str(word);
    }
    if !line.is_empty() {
        ui.label_in(x, y, w, &line, font, c);
        y += step;
    }
    y
}

/// A document's file, read again only when it changes: this runs every frame, and a file is tens of
/// thousands of numbers. Several are held, a project's own and its games and tree.
fn load(path: &str) -> Option<Rc<Value>> {
    type Held = (String, Option<SystemTime>, Option<Rc<Value>>);
    thread_local! {
        static DOCS: RefCell<Vec<Held>> = const { RefCell::new(Vec::new()) };
    }
    let read = |p: &str| std::fs::read_to_string(p).ok().and_then(|t| crate::json::parse(&t).ok()).map(Rc::new);
    let when = std::fs::metadata(path).and_then(|m| m.modified()).ok();
    DOCS.with(|d| {
        let mut d = d.borrow_mut();
        if let Some(e) = d.iter_mut().find(|e| e.0 == path) {
            if e.1 != when {
                e.1 = when;
                e.2 = read(path);
            }
            return e.2.clone();
        }
        let v = read(path);
        if d.len() >= 16 {
            d.remove(0);
        }
        d.push((path.to_string(), when, v.clone()));
        v
    })
}

/// Where the documents are: ORRERY_LINEAGE for a review frame, else the view's word for the queue's.
pub fn dir_of(index: Option<&Value>) -> String {
    std::env::var("ORRERY_LINEAGE").ok().or_else(|| index.map(|d| s(d, "dir"))).unwrap_or_default()
}

fn number(v: f64) -> String {
    let a = v.abs();
    if a >= 1000.0 { format!("{:.0}", v) } else if a >= 100.0 { format!("{:.1}", v) } else if a >= 1.0 { format!("{:.2}", v) } else { format!("{:.3}", v) }
}

/// The tabs this project has documents for, as indices into TABS.
pub fn tabs_of(has_games: bool, has_tree: bool) -> Vec<usize> {
    (0..TABS.len()).filter(|i| (*i != 3 || has_games) && (*i != 4 || has_tree)).collect()
}

pub fn draw(ui: &mut Ui, at: Rect, index: Option<&Value>, st: &mut State, ctl: &mut Option<String>) {
    let t = ui.t;
    let dir = dir_of(index);
    // The projects, as a strip: a press changes the document, and what was chosen in the last one
    // means nothing in the next.
    let mut x = at.x;
    for (i, name) in PROJECTS.iter().enumerate() {
        let w = name.len() as i32 * 8 + 28;
        let r = rect(x, at.y, w, 24);
        let on = st.project.min(PROJECTS.len() - 1) == i;
        if on {
            ui.c.rect(r.x + 4, r.bottom(), r.w - 8, 2, t.up);
        }
        if ui.button(r, name, !on) {
            *st = State { project: i, tab: st.tab, ..Default::default() };
        }
        x += w + 6;
    }
    let project = PROJECTS[st.project.min(PROJECTS.len() - 1)];
    if dir.is_empty() {
        ui.label_in(at.x, at.y + 34, at.w, "No queue, so no lineage: the documents are the queue's own, in plan/lineage.", &F8X13, t.dim);
        return;
    }
    let doc = load(&format!("{}/{}.json", dir, project));
    let games = load(&format!("{}/{}.games.json", dir, project));
    let tree = load(&format!("{}/{}.tree.json", dir, project));
    let films = load(&format!("{}/{}.films.json", dir, project));
    let Some(doc) = doc else {
        ui.label_in(x + 10, at.y + 6, at.right() - x - 10, "not written yet", &F8X13, t.warn);
        wrap(ui, at.x, at.y + 40, at.w.min(760), &format!("{}/{}.json is not there. tools/report/lineage.py QUEUE writes it; the view asks for it when it is missing or ten minutes old, so it comes within a minute or two of the keeper's first pass.", dir, project), &F8X13, t.dim, 4);
        return;
    };
    ui.label_in(x + 10, at.y + 6, at.right() - x - 10, &format!("read {}   {}", s(&doc, "at").replace('T', " "), s(&doc, "title")), &F8X13, t.dim);
    // The tabs: only the ones this project has a document for.
    let have = tabs_of(games.is_some(), tree.is_some());
    if !have.contains(&st.tab) {
        st.tab = 0;
    }
    let mut x = at.x;
    for &i in &have {
        let r = rect(x, at.y + 32, 96, 24);
        let on = st.tab == i;
        if on {
            ui.c.rect(r.x + 4, r.bottom(), r.w - 8, 2, t.up);
        }
        if ui.button(r, TABS[i], !on) {
            st.tab = i;
        }
        x += 100;
    }
    let body = rect(at.x, at.y + 66, at.w, at.h - 66);
    let gens = arr(&doc, "gens");
    if st.sel.as_ref().map(|id| !gens.iter().any(|g| &s(g, "id") == id)).unwrap_or(true) {
        // Nothing chosen: the newest kept generation, else the newest.
        st.sel = gens.iter().rev().find(|g| flag(g, "kept")).or(gens.last()).map(|g| s(g, "id"));
    }
    match st.tab {
        0 => timeline(ui, body, &doc, st),
        1 => changes(ui, body, &doc, st),
        2 => net(ui, body, &doc, st),
        3 => game_tab(ui, body, games.as_deref(), project, st, ctl),
        4 => tree_tab(ui, body, tree.as_deref(), st),
        _ => film_tab(ui, body, &doc, films.as_deref(), project, st, ctl),
    }
}

// ---- Timeline -------------------------------------------------------------------------------

fn timeline(ui: &mut Ui, at: Rect, doc: &Value, st: &mut State) {
    let t = ui.t;
    let all = arr(doc, "gens");
    if all.is_empty() {
        ui.label_in(at.x, at.y, at.w, "No generation is recorded for this project yet.", &F8X13, t.dim);
        return;
    }
    let measure = doc.get("measure").cloned().unwrap_or(Value::Null);
    let zero = n(&measure, "zero").unwrap_or(0.0);
    // How many fit: three pixels a generation at the least. More than fit, and the newest are shown;
    // Older and Newer move the window.
    let label_w = 54;
    let plot_w = at.w - label_w - 12;
    let fit = (plot_w / 3).max(1) as usize;
    let shown = all.len().min(fit);
    st.back = st.back.min(all.len() - shown);
    let first = all.len() - shown - st.back;
    let gens = &all[first..first + shown];
    if all.len() > shown {
        if ui.button(rect(at.right() - 150, at.y - 2, 70, 20), "Older", first > 0) {
            st.back = (st.back + shown / 2).min(all.len() - shown);
        }
        if ui.button(rect(at.right() - 74, at.y - 2, 70, 20), "Newer", st.back > 0) {
            st.back = st.back.saturating_sub(shown / 2);
        }
    }
    let kept = all.iter().filter(|g| flag(g, "kept")).count();
    ui.label_in(at.x, at.y, at.w - 160, &format!("{}: {} generations, {} kept{}. {}", s(&measure, "name"), all.len(), kept,
        if all.len() > shown { format!(" (showing {} to {})", first + 1, first + shown) } else { String::new() }, s(&measure, "bar")), &F8X13, t.ink);
    let step = (plot_w as f64 / shown as f64).min(40.0);
    let x_of = |i: usize| at.x + label_w + (step * (i as f64 + 0.5)) as i32;
    let foot = 64;
    let series = arr(doc, "series");
    let free = at.h - 22 - foot;
    let (h_val, h_z) = if series.is_empty() { (free * 62 / 100, free * 30 / 100) } else { (free * 36 / 100, free * 16 / 100) };
    // The value, with its error, against the value that means no better.
    let pv = rect(at.x + label_w, at.y + 22, plot_w, h_val);
    let vals: Vec<(Option<f64>, f64)> = gens.iter().map(|g| (n(g, "value"), n(g, "se").unwrap_or(0.0))).collect();
    let ends: Vec<f64> = vals.iter().filter_map(|(v, se)| v.map(|v| [v - se, v + se])).flatten().collect();
    let (lo, hi) = robust(&ends, zero);
    let pad = ((hi - lo) * 0.08).max(1e-6);
    let (lo, hi) = (lo - pad, hi + pad);
    ui.outline(pv, t.line);
    let sy = |v: f64| pv.y + pv.h - 1 - ((v.clamp(lo, hi) - lo) / (hi - lo) * (pv.h - 2) as f64) as i32;
    for v in [lo + pad, zero, hi - pad] {
        ui.label_right(pv.x - 4, sy(v) - 5, &number(v), &F6X10, t.dim);
    }
    ui.c.hline(pv.x + 1, sy(zero), pv.w - 2, t.dim);
    ui.label(pv.x + 4, sy(zero) - 11, "no better", &F6X10, t.dim);
    let sel = st.sel.clone().unwrap_or_default();
    let mut pressed: Option<String> = None;
    // z against its own bar, under it.
    let pz = rect(pv.x, pv.bottom() + 16, plot_w, h_z);
    let zs: Vec<(Option<f64>, Option<f64>)> = gens.iter().map(|g| (n(g, "z"), n(g, "bar"))).collect();
    let zabs: Vec<f64> = zs.iter().flat_map(|(z, b)| [z.map(f64::abs), b.map(f64::abs)]).flatten().collect();
    let zmax = robust(&zabs, 1.0).1 * 1.1;
    ui.outline(pz, t.line);
    let zy = |z: f64| pz.y + pz.h / 2 - (z.clamp(-zmax, zmax) / zmax * (pz.h / 2 - 2) as f64) as i32;
    ui.c.hline(pz.x + 1, zy(0.0), pz.w - 2, t.line);
    ui.label_right(pz.x - 4, pz.y, &format!("+{:.0}", zmax), &F6X10, t.dim);
    ui.label_right(pz.x - 4, pz.y + pz.h / 2 - 5, "z 0", &F6X10, t.dim);
    ui.label(pz.x + 4, pz.y + 2, "z, each against its own bar (the tick)", &F6X10, t.dim);
    let bw = ((step * 0.6) as i32).clamp(1, 14);
    for (i, g) in gens.iter().enumerate() {
        let (x, id, keep) = (x_of(i), s(g, "id"), flag(g, "kept"));
        let col = rect(x - (step as i32 / 2).max(1), pv.y, (step as i32).max(2), pz.bottom() - pv.y);
        if id == sel {
            ui.c.rect(col.x, pv.y + 1, col.w, pv.h - 2, blend(t.tile, gold(ui), 0.35));
            ui.c.rect(col.x, pz.y + 1, col.w, pz.h - 2, blend(t.tile, gold(ui), 0.35));
            ui.c.hline(pv.x + 1, sy(zero), pv.w - 2, t.dim);
        }
        if let (Some(v), se) = vals[i] {
            let c = if keep { t.up } else { t.dim };
            if se > 0.0 {
                ui.c.vline(x, sy(v + se), (sy(v - se) - sy(v + se)).max(1), c);
            }
            let r = if step >= 10.0 { 4 } else if step >= 5.0 { 2 } else { 1 };
            if v > hi || v < lo {
                // Off the chart: a mark at the edge and its number, so the rest keep their room.
                let y = if v > hi { pv.y + 3 } else { pv.bottom() - 13 };
                ui.c.rect(x - 3, if v > hi { pv.y + 1 } else { pv.bottom() - 4 }, 7, 3, gold(ui));
                if step >= 5.0 {
                    ui.label(x + 6, y, &number(v), &F6X10, gold(ui));
                }
            } else if keep {
                ui.c.disc(x, sy(v), r + 1, t.up);
            } else if r >= 3 {
                ui.c.ring(x, sy(v), r, t.dim);
            } else {
                ui.c.rect(x - r, sy(v) - r, 2 * r + 1, 2 * r + 1, t.dim);
            }
        }
        if let (Some(z), bar) = zs[i] {
            let (y0, y1) = (zy(z.max(0.0)), zy(z.min(0.0)));
            let passed = bar.map(|b| z >= b).unwrap_or(false);
            ui.c.rect(x - bw / 2, y0, bw.max(1), (y1 - y0).max(1), if keep { t.up } else if passed { gold(ui) } else if z < 0.0 { cold(ui) } else { t.dim });
            if z.abs() > zmax {
                ui.c.rect(x - 3, if z > 0.0 { pz.y + 1 } else { pz.bottom() - 4 }, 7, 3, gold(ui));
            }
            if let Some(b) = bar {
                ui.c.hline(x - bw / 2 - 1, zy(b), bw + 2, t.ink);
            }
        }
        if step >= 28.0 || (i % ((40.0 / step).ceil() as usize).max(1) == 0 && step >= 3.0) {
            let short: String = id.chars().take(((step.max(40.0)) as usize / 6).max(4)).collect();
            ui.label(x - (short.len() as i32 * 3), pz.bottom() + 3, &short, &F6X10, if id == sel { t.ink } else { t.dim });
        }
        ui.tip(col, || {
            let mut l = vec![id.clone(), format!("{}  {}", s(g, "t").replace('T', " "), if keep { "KEPT" } else { "not kept" })];
            if let Some(v) = n(g, "value") {
                l.push(format!("{} {} ± {}", s(&measure, "unit"), number(v), number(n(g, "se").unwrap_or(0.0))));
            }
            if let Some(z) = n(g, "z") {
                l.push(format!("z {:+.2} against a bar of {}", z, n(g, "bar").map(number).unwrap_or_else(|| "none recorded".into())));
            }
            l.push(s(g, "why"));
            l.extend(arr(g, "notes").iter().filter_map(|x| x.as_str().map(str::to_string)));
            l
        });
        if ui.button_hit(col) {
            pressed = Some(id);
        }
    }
    if pressed.is_some() {
        st.sel = pressed;
    }
    // The secondary measures, small, on the same generations.
    let top = pz.bottom() + 18;
    let room = at.bottom() - foot - top;
    if !series.is_empty() && room > 50 {
        let cols = if series.len() > 3 { 3 } else { series.len() as i32 };
        let rows = ((series.len() as i32 + cols - 1) / cols).max(1);
        let (cw, ch) = (at.w / cols, room / rows);
        for (k, sr) in series.iter().take(6).enumerate() {
            let r = rect(at.x + (k as i32 % cols) * cw, top + (k as i32 / cols) * ch, cw - 14, ch - 6);
            small(ui, r, sr, all, first, shown, &sel);
        }
    }
    // The chosen generation, in words.
    if let Some(g) = all.iter().find(|g| s(g, "id") == sel) {
        let y = at.bottom() - foot + 4;
        ui.c.hline(at.x, y - 4, at.w, t.line);
        let head = format!("{}   {}   {}{}", s(g, "id"), s(g, "t").replace('T', " "), if flag(g, "kept") { "kept: " } else { "not kept: " }, s(g, "why"));
        ui.label_in(at.x, y, at.w, &head, &F8X13, t.ink);
        let notes: Vec<String> = arr(g, "notes").iter().filter_map(|x| x.as_str().map(str::to_string)).collect();
        wrap(ui, at.x, y + 16, at.w, &notes.join(". "), &F6X10, t.dim, 4);
    }
}

/// One secondary measure: its line over the generations shown, the kept ones as faint rules.
fn small(ui: &mut Ui, r: Rect, sr: &Value, all: &[Value], first: usize, shown: usize, sel: &str) {
    let t = ui.t;
    let vals = nums(sr.get("values"));
    ui.label_in(r.x, r.y, r.w, &s(sr, "name"), &F6X10, t.ink);
    let plot = rect(r.x + 40, r.y + 13, r.w - 44, r.h - 16);
    if plot.h < 16 {
        return;
    }
    ui.outline(plot, t.line);
    let win: Vec<Option<f64>> = (first..first + shown).map(|i| vals.get(i).copied().flatten()).collect();
    let have: Vec<f64> = win.iter().flatten().copied().collect();
    if have.is_empty() {
        ui.label(plot.x + 6, plot.y + plot.h / 2 - 5, "not recorded", &F6X10, t.dim);
        return;
    }
    let mid = have[have.len() / 2];
    let (lo, hi) = robust(&have, mid);
    let span = (hi - lo).max(1e-9);
    ui.label_right(plot.x - 3, plot.y, &number(hi), &F6X10, t.dim);
    ui.label_right(plot.x - 3, plot.bottom() - 10, &number(lo), &F6X10, t.dim);
    let step = plot.w as f64 / shown as f64;
    let px = |i: usize| plot.x + (step * (i as f64 + 0.5)) as i32;
    let py = |v: f64| plot.bottom() - 3 - ((v.clamp(lo, hi) - lo) / span * (plot.h - 6) as f64) as i32;
    let rare = all.iter().filter(|g| flag(g, "kept")).count() * 2 < all.len();
    for (i, g) in all[first..first + shown].iter().enumerate() {
        if rare && flag(g, "kept") {
            ui.c.vline(px(i), plot.y + 1, plot.h - 2, blend(t.tile, t.up, 0.45));
        }
        if s(g, "id") == sel {
            ui.c.vline(px(i), plot.y + 1, plot.h - 2, gold(ui));
        }
    }
    let mut last: Option<(i32, i32)> = None;
    let c = cold(ui);
    for (i, v) in win.iter().enumerate() {
        match v {
            Some(v) => {
                let p = (px(i), py(*v));
                if let Some(q) = last {
                    thin(ui, q.0, q.1, p.0, p.1, c);
                }
                ui.c.rect(p.0 - 1, p.1 - 1, 3, 3, c);
                last = Some(p);
            }
            None => last = None,
        }
    }
    let unit = s(sr, "unit");
    for (i, v) in win.iter().enumerate() {
        let col = rect(px(i) - (step as i32 / 2).max(1), plot.y, (step as i32).max(2), plot.h);
        let id = s(&all[first + i], "id");
        let name = s(sr, "name");
        let v = *v;
        ui.tip(col, || vec![name, id, v.map(|v| format!("{} {}", number(v), unit)).unwrap_or_else(|| "not recorded".into())]);
    }
}

// ---- Changes: the colour chart ---------------------------------------------------------------

fn changes(ui: &mut Ui, at: Rect, doc: &Value, st: &mut State) {
    let t = ui.t;
    let parts = arr(doc, "parts");
    let rows = arr(doc, "changes");
    let gens = arr(doc, "gens");
    if parts.is_empty() || rows.is_empty() {
        ui.label_in(at.x, at.y, at.w, "No changes are recorded for this project: the document carries no parts to compare.", &F8X13, t.dim);
        return;
    }
    let ch = doc.get("change").cloned().unwrap_or(Value::Null);
    let signed = flag(&ch, "signed");
    let full = n(&ch, "full").filter(|f| *f > 0.0).unwrap_or(1.0);
    let y = wrap(ui, at.x, at.y, at.w - 250, &format!("A row a generation, a column a part, a cell {}.", s(&ch, "what")), &F8X13, t.ink, 2);
    if ui.button(rect(at.right() - 244, at.y, 100, 22), "One scale", st.by_row) {
        st.by_row = false;
    }
    if ui.button(rect(at.right() - 140, at.y, 136, 22), "Each row's own", !st.by_row) {
        st.by_row = true;
    }
    let by_row = st.by_row;
    let (label_w, total_w, legend_h, head_h) = (200, 96, 46, 40);
    let grid = rect(at.x + label_w, y + head_h, at.w - label_w - total_w - 20, at.bottom() - y - head_h - legend_h);
    let np = parts.len();
    let cx = |i: usize| grid.x + (grid.w as f64 * i as f64 / np as f64) as i32;
    // The groups, bracketed over their columns, and each column's mean under them.
    let mut g0 = 0;
    while g0 < np {
        let name = s(&parts[g0], "group");
        let mut g1 = g0;
        while g1 + 1 < np && s(&parts[g1 + 1], "group") == name {
            g1 += 1;
        }
        let (xa, xb) = (cx(g0), cx(g1 + 1) - 2);
        ui.c.hline(xa, y + 13, (xb - xa).max(1), t.dim);
        ui.c.vline(xa, y + 13, 4, t.dim);
        ui.c.vline(xb, y + 13, 4, t.dim);
        ui.label_in(xa + 2, y, (xb - xa - 2).max(6), &name, &F6X10, t.dim);
        g0 = g1 + 1;
    }
    let mut mean = vec![(0.0f64, 0usize); np];
    let cells: Vec<Vec<Option<f64>>> = rows.iter().map(|r| nums(r.get("rel"))).collect();
    for r in &cells {
        for (i, v) in r.iter().enumerate().take(np) {
            if let Some(v) = v {
                mean[i].0 += v.abs();
                mean[i].1 += 1;
            }
        }
    }
    for i in 0..np {
        let m = if mean[i].1 > 0 { mean[i].0 / mean[i].1 as f64 } else { 0.0 };
        let r = rect(cx(i), y + 20, (cx(i + 1) - cx(i) - 1).max(1), 14);
        ui.c.rect(r.x, r.y, r.w, r.h, heat(ui, m / full, false));
        let name = s(&parts[i], "name");
        let size = n(&parts[i], "n");
        ui.tip(r, || vec![name, format!("moved {} on average over the generations that can be compared", number(m)), size.map(|z| format!("{} numbers in it", z)).unwrap_or_default()]);
    }
    ui.label_right(grid.x - 6, y + 22, "each part's mean", &F6X10, t.dim);
    ui.label(grid.right() + 8, y + 22, "the row's median", &F6X10, t.dim);
    // The rows, scrolled when there are more than fit.
    let row_h = (grid.h / rows.len().max(1) as i32).clamp(13, 20);
    let list = rect(at.x, grid.y, at.w, grid.h);
    let (area, first, visible) = ui.scroll_list(list, rows.len(), row_h, &mut st.off[1]);
    let sel = st.sel.clone().unwrap_or_default();
    let mut pressed: Option<String> = None;
    let mut hover: Option<(String, String, Option<f64>, String)> = None;
    for (k, row) in rows.iter().enumerate().skip(first).take(visible) {
        let ry = area.y + (k - first) as i32 * row_h;
        let id = s(row, "id");
        let from = s(row, "from");
        let g = gens.iter().find(|g| s(g, "id") == id);
        let keep = g.map(|g| flag(g, "kept")).unwrap_or(false);
        let whole = rect(at.x, ry, area.w, row_h);
        if id == sel {
            ui.c.rect(at.x, ry, label_w - 4, row_h - 1, blend(t.tile, gold(ui), 0.35));
        }
        if keep {
            ui.c.disc(at.x + 6, ry + row_h / 2, 3, t.up);
        }
        ui.label_in(at.x + 14, ry + (row_h - 10) / 2, label_w - 20, &if from.is_empty() { id.clone() } else { format!("{}  from {}", id, from) }, &F6X10, if keep { t.ink } else { t.dim });
        let r = &cells[k];
        let mut mags: Vec<f64> = r.iter().take(np).flatten().map(|v| v.abs()).collect();
        mags.sort_by(|a, b| a.partial_cmp(b).unwrap_or(std::cmp::Ordering::Equal));
        // Each row's own: against its second largest cell, so one cell that began near nought (a head
        // that starts at zero moves by many times itself) does not black out the rest of its row.
        let own = if mags.len() >= 2 { mags[mags.len() - 2] } else { mags.last().copied().unwrap_or(0.0) };
        let full = if by_row && own > 0.0 { own } else { full };
        for i in 0..np {
            let c = rect(cx(i), ry, (cx(i + 1) - cx(i) - 1).max(1), row_h - 1);
            match r.get(i).copied().flatten() {
                Some(v) => {
                    ui.c.rect(c.x, c.y, c.w, c.h, heat(ui, v / full, signed));
                    if v.abs() > full * 1.5 && c.w >= 5 {
                        // Past the strongest colour: a mark, so a saturated cell is not read as "full".
                        ui.c.rect(c.x + c.w / 2 - 1, c.y + c.h / 2 - 1, 2, 2, t.ink);
                    }
                }
                None => {
                    ui.c.rect(c.x, c.y, c.w, c.h, nothing(ui));
                }
            }
            if ui.is_hot(c) {
                hover = Some((id.clone(), s(&parts[i], "name"), r.get(i).copied().flatten(), from.clone()));
                ui.c.frame(c.x - 1, c.y - 1, c.w + 2, c.h + 2, t.ink);
            }
        }
        if !mags.is_empty() {
            let m = mags[mags.len() / 2];
            let w = ((m / full).min(1.0) * (total_w - 40) as f64) as i32;
            ui.c.rect(grid.right() + 8, ry + 2, w.max(1), row_h - 5, if keep { t.up } else { t.dim });
            ui.label(grid.right() + 12 + w, ry + (row_h - 10) / 2, &number(m), &F6X10, t.dim);
        } else {
            ui.label(grid.right() + 8, ry + (row_h - 10) / 2, "nothing to compare", &F6X10, t.dim);
        }
        if ui.button_hit(rect(whole.x, whole.y, label_w - 4, row_h)) {
            pressed = Some(id);
        }
    }
    if pressed.is_some() {
        st.sel = pressed;
    }
    // The legend, and the cell under the pointer in words.
    let ly = at.bottom() - legend_h + 10;
    let steps = 9;
    for k in 0..steps {
        let v = if signed { -1.0 + 2.0 * k as f64 / (steps - 1) as f64 } else { k as f64 / (steps - 1) as f64 };
        ui.c.rect(at.x + k * 26, ly, 25, 14, heat(ui, v, signed));
    }
    ui.outline(rect(at.x, ly, steps * 26 - 1, 14), t.line);
    ui.label(at.x, ly + 18, &if signed { format!("-{}", number(full)) } else { "0".into() }, &F6X10, t.dim);
    ui.label_right(at.x + steps * 26, ly + 18, &format!("{}{}", if signed { "+" } else { "" }, number(full)), &F6X10, t.dim);
    let lx = at.x + steps * 26 + 16;
    ui.c.rect(lx, ly, 14, 14, nothing(ui));
    ui.label(lx + 20, ly + 2, "not comparable or untouched", &F6X10, t.dim);
    ui.label(lx + 20, ly + 18, "a dot in a full cell: past the scale", &F6X10, t.dim);
    let wx = lx + 250;
    match hover {
        Some((id, part, v, from)) => {
            let said = match v {
                Some(v) if signed => format!("{:+.3} (the value times {:.3})", v, 2f64.powf(v)),
                Some(v) => format!("{} of it moved", number(v)),
                None => "not comparable or untouched".into(),
            };
            ui.label_in(wx, ly + 2, at.right() - wx, &format!("{}: {}", id, part), &F8X13, t.ink);
            ui.label_in(wx, ly + 18, at.right() - wx, &format!("{}{}", said, if from.is_empty() { String::new() } else { format!(", read against {}", from) }), &F6X10, t.dim);
        }
        None => {
            ui.label_in(wx, ly + 2, at.right() - wx, "Point at a cell for its generation, its part and its number.", &F6X10, t.dim);
        }
    }
}

// ---- Net -------------------------------------------------------------------------------------

/// Where each unit of each layer is drawn, so the wires can find them.
type Places = Vec<Vec<(i32, i32)>>;

/// A layer's cells: one a group when the document pools it (1,203 switches as 26 blocks), one a unit
/// otherwise. A layer that names every unit AND says which family each belongs to (treadcore's dials)
/// is drawn by unit: its groups are a partition, not the cells.
fn pooled(layer: &Value) -> bool {
    let units = n(layer, "n").unwrap_or(0.0) as usize;
    !arr(layer, "groups").is_empty() && arr(layer, "labels").len() != units
}
/// What cell `i` of a layer is called.
fn cell_name(layer: &Value, i: usize) -> String {
    if pooled(layer) {
        arr(layer, "groups").get(i).map(|g| s(g, "name")).unwrap_or_default()
    } else {
        arr(layer, "labels").get(i).and_then(|x| x.as_str().map(str::to_string)).unwrap_or_default()
    }
}

fn net(ui: &mut Ui, at: Rect, doc: &Value, st: &mut State) {
    let t = ui.t;
    let Some(netdoc) = doc.get("net").filter(|v| !matches!(v, Value::Null)) else {
        ui.label_in(at.x, at.y, at.w, "No net is drawn for this project: the document carries none.", &F8X13, t.dim);
        return;
    };
    let layers = arr(netdoc, "layers");
    let of = netdoc.get("of");
    let gens = arr(doc, "gens");
    let drawn: Vec<&Value> = gens.iter().filter(|g| of.and_then(|o| o.get(&s(g, "id"))).is_some()).collect();
    if layers.is_empty() || drawn.is_empty() {
        ui.label_in(at.x, at.y, at.w, "No generation's net was read: nothing to draw.", &F8X13, t.dim);
        return;
    }
    // The generations whose nets were read, on the left.
    let list_w = 190;
    let list = rect(at.x, at.y, list_w, at.h - 4);
    let mut sel = st.sel.clone().filter(|id| drawn.iter().any(|g| &s(g, "id") == id)).unwrap_or_else(|| s(drawn[drawn.len() - 1], "id"));
    if st.brought.as_ref() != Some(&sel) {
        // Chosen elsewhere (the Timeline, the Changes): bring it into view once, then leave the wheel alone.
        let at_row = drawn.iter().position(|g| s(g, "id") == sel).unwrap_or(0);
        st.off[2] = at_row.saturating_sub((list.h / 18 / 2).max(1) as usize);
        st.brought = Some(sel.clone());
    }
    let (area, first, visible) = ui.scroll_list(list, drawn.len(), 18, &mut st.off[2]);
    for (k, g) in drawn.iter().enumerate().skip(first).take(visible) {
        let r = rect(area.x, area.y + (k - first) as i32 * 18, area.w - 2, 17);
        let id = s(g, "id");
        if id == sel {
            ui.c.rect(r.x, r.y, r.w, r.h, blend(t.tile, gold(ui), 0.35));
        }
        if flag(g, "kept") {
            ui.c.disc(r.x + 6, r.y + 8, 3, t.up);
        }
        ui.label_in(r.x + 14, r.y + 3, r.w - 16, &id, &F6X10, if flag(g, "kept") { t.ink } else { t.dim });
        if ui.button_hit(r) {
            sel = id;
        }
    }
    st.sel = Some(sel.clone());
    st.brought = Some(sel.clone());
    let me = of.and_then(|o| o.get(&sel)).cloned().unwrap_or(Value::Null);
    let from_id = arr(doc, "changes").iter().find(|c| s(c, "id") == sel).map(|c| s(c, "from")).unwrap_or_default();
    let base = of.and_then(|o| o.get(&from_id)).cloned();
    let body = rect(at.x + list_w + 14, at.y, at.w - list_w - 14, at.h);
    // As it fires, or what changed.
    if ui.button(rect(body.x, body.y, 110, 22), "As it fires", st.compare) {
        st.compare = false;
    }
    let can = base.is_some();
    if can && ui.button(rect(body.x + 116, body.y, 190, 22), &format!("Change from {}", from_id), !st.compare) {
        st.compare = true;
    }
    if !can {
        st.compare = false;
        ui.label_in(body.x + 124, body.y + 5, body.w - 130, &if from_id.is_empty() { "nothing recorded to compare it with".to_string() } else { format!("{}'s net was not read: no change to draw", from_id) }, &F6X10, t.dim);
    }
    let acts: Vec<Vec<Option<f64>>> = arr(&me, "act").iter().map(|a| nums(Some(a))).collect();
    let was: Vec<Vec<Option<f64>>> = base.as_ref().map(|b| arr(b, "act").iter().map(|a| nums(Some(a))).collect()).unwrap_or_default();
    let compare = st.compare;
    let value = |l: usize, i: usize| -> Option<f64> {
        let v = acts.get(l).and_then(|a| a.get(i)).copied().flatten()?;
        if compare {
            Some(v - was.get(l).and_then(|a| a.get(i)).copied().flatten()?)
        } else {
            Some(v)
        }
    };
    let foot = 58;
    let stage = rect(body.x, body.y + 30, body.w, body.h - 30 - foot);
    let nl = layers.len() as i32;
    // A net of two layers does not need the whole width between them.
    let col_w = (stage.w / nl).min(380);
    let mut places: Places = Vec::new();
    let mut cells: Vec<(Rect, usize, usize)> = Vec::new();
    // Lay every layer out first, so the wires can be drawn under the cells.
    let mut geo: Vec<(Rect, Vec<Rect>, bool)> = Vec::new();
    for (l, layer) in layers.iter().enumerate() {
        let col = rect(stage.x + l as i32 * col_w, stage.y + 16, col_w - 30, stage.h - 16);
        let labels = arr(layer, "labels");
        let count = if pooled(layer) { arr(layer, "groups").len() } else { n(layer, "n").unwrap_or(0.0) as usize };
        let mut rs = Vec::new();
        let rowed = pooled(layer) || (!labels.is_empty() && count <= 48);
        if rowed {
            let rh = (col.h / count.max(1) as i32).clamp(9, 22);
            for i in 0..count {
                rs.push(rect(col.right() - rh - 2, col.y + i as i32 * rh, rh - 2, rh - 2));
            }
        } else {
            // A grid as near the column's own shape as the count allows.
            let mut cols = ((count as f64 * col.w as f64 / col.h.max(1) as f64).sqrt().ceil() as i32).max(1);
            let side = loop {
                let rows = (count as i32 + cols - 1) / cols;
                let side = (col.w / cols).min(col.h / rows.max(1));
                if side >= 5 || cols <= 1 {
                    break side.clamp(3, 30);
                }
                cols -= 1;
            };
            let cols = (col.w / side).max(1).min(count.max(1) as i32);
            for i in 0..count {
                rs.push(rect(col.x + (i as i32 % cols) * side, col.y + (i as i32 / cols) * side, side - 1, side - 1));
            }
        }
        places.push(rs.iter().map(|r| (r.x + r.w / 2, r.y + r.h / 2)).collect());
        geo.push((col, rs, rowed));
    }
    // The wires: gold lifts, blue holds down. Not drawn over a difference, which is about the cells.
    if !compare {
        let wires = arr(&me, "wires");
        let top = wires.iter().filter_map(|w| w.as_array().and_then(|a| a.get(3)).and_then(|x| x.as_num())).map(f64::abs).fold(1e-9, f64::max);
        for w in wires {
            let Some(a) = w.as_array() else { continue };
            let g = |i: usize| a.get(i).and_then(|x| x.as_num()).unwrap_or(0.0);
            let (l, i, j, wt) = (g(0) as usize, g(1) as usize, g(2) as usize, g(3));
            let (Some(p), Some(q)) = (places.get(l).and_then(|v| v.get(i)), places.get(l + 1).and_then(|v| v.get(j))) else { continue };
            let c = blend(t.tile, if wt >= 0.0 { gold(ui) } else { cold(ui) }, 0.25 + 0.75 * (wt.abs() / top));
            thin(ui, p.0, p.1, q.0, q.1, c);
        }
    }
    for (l, layer) in layers.iter().enumerate() {
        let (col, rs, rowed) = &geo[l];
        let is_pooled = pooled(layer);
        ui.label_in(col.x, stage.y, col_w - 8, &s(layer, "name"), &F8X13, t.ink);
        // A layer drawn as rows may hold counts, not shares: it is scaled by its own largest.
        let scale = if *rowed {
            (0..rs.len()).filter_map(|i| acts.get(l).and_then(|a| a.get(i)).copied().flatten()).map(f64::abs).fold(1e-9, f64::max).max(if is_pooled { 1e-9 } else { 1.0 })
        } else {
            1.0
        };
        for (i, r) in rs.iter().enumerate() {
            let v = value(l, i);
            let c = match v {
                Some(v) => heat(ui, v / scale * if compare { 3.0 } else { 1.0 }, true),
                None => nothing(ui),
            };
            ui.c.rect(r.x, r.y, r.w, r.h, c);
            if r.w >= 6 {
                ui.c.frame(r.x, r.y, r.w, r.h, t.line);
            }
            if *rowed {
                let name = cell_name(layer, i);
                if r.h >= 9 {
                    ui.label_right(r.x - 5, r.y + (r.h - 10) / 2 + 1, &name.chars().take(((col.w - r.w - 12) / 6).max(4) as usize).collect::<String>(), &F6X10, t.dim);
                }
            }
            cells.push((*r, l, i));
        }
    }
    // What is under the pointer.
    for (r, l, i) in &cells {
        let layer = &layers[*l];
        let name = match cell_name(layer, *i) {
            nm if nm.is_empty() => format!("unit {}", i),
            nm if pooled(layer) => format!("{} ({} of them)", nm, arr(layer, "groups").get(*i).map(|g| s(g, "n")).unwrap_or_default()),
            nm => nm,
        };
        let now = acts.get(*l).and_then(|a| a.get(*i)).copied().flatten();
        let then = was.get(*l).and_then(|a| a.get(*i)).copied().flatten();
        let (lname, sel2, from2) = (s(layer, "name"), sel.clone(), from_id.clone());
        ui.tip(*r, || {
            let mut out = vec![format!("{}: {}", lname, name), format!("{}: {}", sel2, now.map(number).unwrap_or_else(|| "not recorded".into()))];
            if let (Some(a), Some(b)) = (now, then) {
                out.push(format!("{}: {}   change {:+.3}", from2, number(b), a - b));
            }
            out
        });
    }
    // The difference, counted: the improvement in words.
    let fy = at.bottom() - foot + 4;
    ui.c.hline(body.x, fy - 4, body.w, t.line);
    let mut y = fy;
    if compare {
        let (mut woke, mut slept, mut moved) = (0, 0, 0);
        for l in 1..layers.len().saturating_sub(1) {
            for i in 0..acts.get(l).map(|a| a.len()).unwrap_or(0) {
                if let (Some(a), Some(b)) = (acts[l][i], was.get(l).and_then(|w| w.get(i)).copied().flatten()) {
                    woke += (b == 0.0 && a > 0.0) as i32;
                    slept += (b > 0.0 && a == 0.0) as i32;
                    moved += ((a - b).abs() > 0.05) as i32;
                }
            }
        }
        ui.label_in(body.x, y, body.w, &format!("{} against {}: {} hidden units fire that were silent, {} fell silent, {} moved by more than 0.05. Orange fires more, blue less.", sel, from_id, woke, slept, moved), &F8X13, t.ink);
        y += 16;
    } else if acts.iter().all(|a| a.iter().all(|v| v.is_none())) {
        ui.label_in(body.x, y, body.w, &format!("{}: its play was not recorded, so no cell is lit: the wires are its strongest weights.", sel), &F8X13, t.warn);
        y += 16;
    } else if let Some(d) = me.get("dead").and_then(|d| d.as_array()) {
        let dead: Vec<String> = d.iter().enumerate().filter_map(|(i, x)| x.as_num().map(|v| format!("{} of layer {}", v, i + 1))).collect();
        ui.label_in(body.x, y, body.w, &format!("{}: units that never fire on the probe: {}. Orange fires, blue is negative; a gold wire lifts, a blue one holds down.", sel, dead.join(", ")), &F8X13, t.ink);
        y += 16;
    }
    wrap(ui, body.x, y, body.w, &format!("The probe: {}.", s(netdoc, "probe")), &F6X10, t.dim, 3);
}

// ---- Games: a board ---------------------------------------------------------------------------

/// The squares that differ between two boards: a move's from and to (and a count's, when a crown moves).
pub fn moved(a: &str, b: &str) -> Vec<usize> {
    a.bytes().zip(b.bytes()).enumerate().filter(|(_, (x, y))| x != y).map(|(i, _)| i).collect()
}

fn board(ui: &mut Ui, at: Rect, now: &str, before: Option<&str>) {
    let t = ui.t;
    let sq = at.w / 8;
    // A board is a board in either theme: stone and felt, so pale and dark pieces both stand off both squares.
    let (light, dim_sq) = (0xb9b29c, 0x6f6a58);
    let lit = before.map(|b| moved(b, now)).unwrap_or_default();
    for (i, ch) in now.bytes().take(64).enumerate() {
        let (f, r) = ((i % 8) as i32, (i / 8) as i32);
        let cell = rect(at.x + f * sq, at.y + r * sq, sq, sq);
        ui.c.rect(cell.x, cell.y, sq, sq, if (f + r) % 2 == 0 { light } else { dim_sq });
        if lit.contains(&i) {
            ui.c.frame(cell.x, cell.y, sq, sq, gold(ui));
            ui.c.frame(cell.x + 1, cell.y + 1, sq - 2, sq - 2, gold(ui));
        }
        if ch == b'.' {
            continue;
        }
        // A piece is a disc and its letter: the fonts have no chessmen, and a letter is what a
        // score sheet uses anyway. White is pale with dark ink, Black dark with pale; the piece
        // that wears the crown has a gold ring whatever it was born.
        let white = ch.is_ascii_uppercase();
        let (cx, cy, rad) = (cell.x + sq / 2, cell.y + sq / 2, sq * 36 / 100);
        let (fill, ink) = if white { (0xf4f1e6, 0x1a1a1a) } else { (0x24262b, 0xf0ede4) };
        ui.c.disc(cx, cy, rad + 1, if white { 0x1a1a1a } else { 0x8a8a8a });
        ui.c.disc(cx, cy, rad, fill);
        if ch.eq_ignore_ascii_case(&b'k') {
            ui.c.ring(cx, cy, rad + 2, gold(ui));
            ui.c.ring(cx, cy, rad + 3, gold(ui));
        }
        let letter = (ch as char).to_ascii_uppercase().to_string();
        ui.c.text(cx - 4, cy - 6, &letter, &F8X13, ink);
    }
    ui.outline(rect(at.x - 1, at.y - 1, sq * 8 + 2, sq * 8 + 2), t.line);
    for i in 0..8 {
        ui.c.text(at.x + i * sq + sq / 2 - 3, at.y + sq * 8 + 4, &((b'a' + i as u8) as char).to_string(), &F6X10, t.dim);
        ui.c.text(at.x - 10, at.y + i * sq + sq / 2 - 5, &(8 - i).to_string(), &F6X10, t.dim);
    }
}

/// "12. Nf3" for a ply: White's moves are numbered, Black's follow three dots.
pub fn move_word(ply: usize, san: &str) -> String {
    if ply == 0 {
        "the start".to_string()
    } else if ply % 2 == 1 {
        format!("{}. {}", (ply + 1) / 2, san)
    } else {
        format!("{}... {}", ply / 2, san)
    }
}

fn game_tab(ui: &mut Ui, at: Rect, doc: Option<&Value>, project: &str, st: &mut State, ctl: &mut Option<String>) {
    let t = ui.t;
    let Some(doc) = doc else { return };
    let games = arr(doc, "games");
    if games.is_empty() {
        ui.label_in(at.x, at.y, at.w, "The games file holds no game.", &F8X13, t.dim);
        return;
    }
    let y0 = wrap(ui, at.x, at.y, at.w, &format!("{} games chosen from {} scanned. {}", games.len(), s(doc, "scanned"), s(doc, "how")), &F6X10, t.dim, 2) + 4;
    let list_w = (at.w * 30 / 100).clamp(260, 420);
    let list = rect(at.x, y0, list_w, at.bottom() - y0);
    let (area, first, visible) = ui.scroll_list(list, games.len(), 34, &mut st.off[3]);
    st.game = st.game.min(games.len() - 1);
    for (k, g) in games.iter().enumerate().skip(first).take(visible) {
        let r = rect(area.x, area.y + (k - first) as i32 * 34, area.w - 2, 32);
        if k == st.game {
            ui.c.rect(r.x, r.y, r.w, r.h, blend(t.tile, gold(ui), 0.35));
        }
        if flag(g, "best_of_gen") {
            ui.c.disc(r.x + 6, r.y + 8, 3, t.up);
        }
        ui.label_in(r.x + 14, r.y + 2, r.w - 16, &format!("{}  {}  {} plies  {}", s(g, "gen"), s(g, "result"), s(g, "plies"), s(g, "end")), &F8X13, t.ink);
        let why = arr(g, "why").first().and_then(|x| x.as_str()).unwrap_or("").to_string();
        ui.label_in(r.x + 14, r.y + 17, r.w - 16, &why, &F6X10, t.dim);
        if ui.button_hit(r) && k != st.game {
            st.game = k;
            st.ply = 0;
            st.play = false;
        }
    }
    let g = &games[st.game];
    let boards = arr(g, "boards");
    let san = arr(g, "san");
    if boards.is_empty() {
        ui.label_in(at.x + list_w + 20, y0, at.w - list_w - 20, "This game carries no boards to replay.", &F8X13, t.dim);
        return;
    }
    let last = boards.len() - 1;
    // The replay's clock: a ply every 0.7 s from where Play was pressed, stopped at the end.
    if st.play {
        if let Some(t0) = st.play_t0 {
            st.ply = (st.play_from + (t0.elapsed().as_secs_f64() / 0.7) as usize).min(last);
            if st.ply == last {
                st.play = false;
            }
        }
    }
    st.ply = st.ply.min(last);
    let right = rect(at.x + list_w + 28, y0, at.w - list_w - 28, at.bottom() - y0);
    let side_w = (right.w * 40 / 100).clamp(220, 420);
    let sq = (((right.h - 70) / 8).min((right.w - side_w - 30) / 8)).clamp(20, 72);
    let bd = rect(right.x + 12, right.y + 22, sq * 8, sq * 8);
    ui.label_in(right.x, right.y, bd.w + 12, &format!("{} (White) against {} (Black)", s(g, "white"), s(g, "black")), &F8X13, t.ink);
    let now = boards[st.ply].as_str().unwrap_or("");
    let before = if st.ply > 0 { boards[st.ply - 1].as_str() } else { None };
    board(ui, bd, now, before);
    // The controls.
    let cy = bd.bottom() + 20;
    let mut jump: Option<usize> = None;
    let names = ["Start", "Back", if st.play { "Pause" } else { "Play" }, "On", "End"];
    for (i, name) in names.iter().enumerate() {
        if ui.button(rect(bd.x + i as i32 * 66, cy, 62, 22), name, true) {
            match i {
                0 => jump = Some(0),
                1 => jump = Some(st.ply.saturating_sub(1)),
                2 => {
                    st.play = !st.play;
                    if st.play {
                        if st.ply == last {
                            st.ply = 0;
                        }
                        st.play_t0 = Some(Instant::now());
                        st.play_from = st.ply;
                    }
                }
                3 => jump = Some((st.ply + 1).min(last)),
                _ => jump = Some(last),
            }
        }
    }
    let word = if st.ply == 0 { "the start".to_string() } else { move_word(st.ply, san.get(st.ply - 1).and_then(|x| x.as_str()).unwrap_or("?")) };
    ui.label_in(bd.x + 5 * 66 + 6, cy + 5, bd.right() - bd.x - 5 * 66, &format!("{}  ({}/{})", word, st.ply, last), &F8X13, t.ink);
    // A Writ or a count moves no piece, or moves the crown: said under the board when this ply is one.
    if let Some(m) = arr(g, "marks").iter().find(|m| n(m, "ply").map(|p| p as usize) == Some(st.ply)) {
        ui.label_in(bd.x, cy + 28, right.right() - bd.x, &s(m, "what"), &F8X13, gold(ui));
    }
    // The side: why it was chosen, its turning points, the moves near this one.
    let sx = bd.right() + 26;
    let sw = right.right() - sx;
    let mut y = right.y;
    ui.label_in(sx, y, sw, &format!("{}  {}  {}", s(g, "id"), s(g, "result"), s(g, "end")), &F6X10, t.dim);
    y += 14;
    for w in arr(g, "why") {
        y = wrap(ui, sx, y, sw, w.as_str().unwrap_or(""), &F8X13, t.ink, 3);
    }
    y += 6;
    let marks = arr(g, "marks");
    if !marks.is_empty() {
        ui.label(sx, y, "Turning points: press one to go there", &F6X10, t.dim);
        y += 14;
        for m in marks.iter().take(((at.bottom() - y - 90) / 20).max(1) as usize) {
            let ply = n(m, "ply").unwrap_or(0.0) as usize;
            let r = rect(sx, y, sw, 18);
            if ply == st.ply {
                ui.c.rect(r.x, r.y, r.w, r.h, blend(t.tile, gold(ui), 0.35));
            }
            ui.label_in(r.x + 4, r.y + 3, r.w - 8, &format!("{:>3}  {}", ply, s(m, "what")), &F8X13, t.ink);
            if ui.button_hit(r) {
                jump = Some(ply.min(last));
            }
            y += 20;
        }
    }
    y += 6;
    let lo = st.ply.saturating_sub(7);
    let near: Vec<String> = (lo..(st.ply + 8).min(last)).map(|p| {
        let m = move_word(p + 1, san.get(p).and_then(|x| x.as_str()).unwrap_or("?"));
        if p + 1 == st.ply { format!("[{}]", m) } else { m }
    }).collect();
    y = wrap(ui, sx, y, sw, &near.join("  "), &F6X10, t.dim, 4);
    let film = s(g, "film");
    if !film.is_empty() {
        let name = film.rsplit('/').next().unwrap_or("").to_string();
        if ui.button(rect(sx, y + 6, 130, 22), "Open its film", true) {
            *ctl = Some(format!("lineage open {} {}", project, name));
        }
    }
    if let Some(p) = jump {
        st.ply = p;
        st.play = false;
    }
}

// ---- Tree: the known space --------------------------------------------------------------------

/// Eight colours a style is told by; a style's `key` picks one.
const STYLE: [Rgb; 8] = [0x3987e5, 0xd95926, 0x4a9c5a, 0xb0a020, 0x9a5fc0, 0x2aa7a0, 0xc04f7a, 0x8a8a8a];

fn tree_tab(ui: &mut Ui, at: Rect, doc: Option<&Value>, st: &mut State) {
    let t = ui.t;
    let Some(doc) = doc else { return };
    let Some(root) = doc.get("root") else {
        ui.label_in(at.x, at.y, at.w, "The tree file holds no root.", &F8X13, t.dim);
        return;
    };
    let styles = arr(doc, "styles");
    let style_key = |name: &str| styles.iter().find(|x| s(x, "name") == name).and_then(|x| n(x, "key")).map(|k| k as usize % 8);
    // Walk to the branch entered; a path that no longer exists (the file was written again) is cut.
    let mut node = root;
    let mut crumbs: Vec<String> = vec!["the start".into()];
    let mut depth_ok = 0;
    for (d, &k) in st.path.iter().enumerate() {
        match arr(node, "kids").get(k) {
            Some(kid) => {
                node = kid;
                crumbs.push(move_word(d + 1, &s(kid, "san")));
                depth_ok = d + 1;
            }
            None => break,
        }
    }
    st.path.truncate(depth_ok);
    let y0 = wrap(ui, at.x, at.y, at.w, &format!("{} positions, {} moves between them, {} of theory, from {} games. {}", s(doc, "positions"), s(doc, "edges"), s(doc, "theory_edges"), s(doc, "games"), s(doc, "source")), &F6X10, t.dim, 2) + 2;
    // The way here, each step a way back.
    let mut x = at.x;
    let mut cut: Option<usize> = None;
    for (i, c) in crumbs.iter().enumerate() {
        let w = c.len() as i32 * 8 + 16;
        if x + w > at.right() - 360 {
            break;
        }
        if ui.button(rect(x, y0, w, 20), c, i + 1 < crumbs.len()) {
            cut = Some(i);
        }
        x += w + 4;
    }
    if let Some(i) = cut {
        st.path.truncate(i);
        return;
    }
    let side_w = 350;
    let ice = rect(at.x, y0 + 28, at.w - side_w - 16, at.bottom() - y0 - 28 - 18);
    let levels = 7;
    let lw = ice.w / levels;
    let mut entered: Option<Vec<usize>> = None;
    // Depth first, each node a slab as tall as its share of its parent's games.
    let mut stack: Vec<(&Value, i32, f64, f64, Vec<usize>, String)> = vec![(node, 0, ice.y as f64, ice.bottom() as f64, vec![], crumbs.join(" "))];
    while let Some((nd, level, ya, yb, trail, said)) = stack.pop() {
        let r = rect(ice.x + level * lw, ya as i32, lw - 2, ((yb - ya) as i32 - 1).max(1));
        let score = n(nd, "score").unwrap_or(0.5);
        let fill = heat(ui, (score - 0.5) * 4.0, true);
        ui.c.rect(r.x, r.y, r.w, r.h, fill);
        let style = s(nd, "style");
        if let Some(k) = style_key(&style) {
            ui.c.rect(r.x, r.y, 4, r.h, STYLE[k]);
        }
        if flag(nd, "theory") {
            ui.c.rect(r.right() - 3, r.y, 3, r.h, gold(ui));
        }
        if r.h >= 11 {
            let name = s(nd, "name");
            let text = if level == 0 { format!("{} games", s(nd, "n")) } else { format!("{} {}{}", s(nd, "san"), s(nd, "n"), if name.is_empty() { String::new() } else { format!("  {}", name) }) };
            ui.label_in(r.x + 7, r.y + (r.h.min(14) - 10) / 2 + 1, r.w - 12, &text, &F6X10, t.ink);
        }
        let (games, w, d, l) = (n(nd, "n").unwrap_or(0.0), n(nd, "w"), n(nd, "d"), n(nd, "l"));
        let rule = styles.iter().find(|x| s(x, "name") == style).map(|x| s(x, "what")).unwrap_or_default();
        let (said2, name2, theory) = (said.clone(), s(nd, "name"), flag(nd, "theory"));
        ui.tip(r, || {
            let mut out = vec![said2, format!("{} games, White's share {:.3}", games, score)];
            if let (Some(w), Some(d), Some(l)) = (w, d, l) {
                out.push(format!("for the side that moved: {} won, {} drawn, {} lost", w, d, l));
            }
            if !name2.is_empty() {
                out.push(name2);
            }
            if theory {
                out.push("a move of opening theory (the gold edge)".into());
            }
            if !style.is_empty() {
                out.push(format!("style: {}. {}", style, rule));
            }
            out
        });
        if level > 0 && ui.button_hit(r) {
            entered = Some(trail.clone());
        }
        if level + 1 >= levels {
            continue;
        }
        let total = games.max(1.0);
        let mut y = ya;
        for (k, kid) in arr(nd, "kids").iter().enumerate() {
            let h = (yb - ya) * n(kid, "n").unwrap_or(0.0) / total;
            if h >= 2.0 {
                let mut tr = trail.clone();
                tr.push(k);
                stack.push((kid, level + 1, y, y + h, tr, format!("{} {}", said, move_word(st.path.len() + level as usize + 1, &s(kid, "san")))));
            }
            y += h;
        }
    }
    if let Some(tr) = entered {
        st.path.extend(tr);
    }
    ui.label_in(ice.x, ice.bottom() + 4, ice.w, "A slab's height is its share of the games. Orange favours White, blue Black; a gold edge is theory; the left stripe is its style. Press a slab to enter it.", &F6X10, t.dim);
    // The side: the table as stored, and the styles with their rules.
    let sx = at.right() - side_w;
    let mut y = y0;
    if let Some(b) = doc.get("btree").filter(|v| !matches!(v, Value::Null)) {
        ui.label(sx, y, "The table, as its B-tree is stored", &F8X13, t.ink);
        y += 18;
        let (interior, leaves) = (n(b, "interior_pages").unwrap_or(0.0), n(b, "leaf_pages").unwrap_or(0.0));
        // Root, interior pages, leaves: three tiers, the counts beside them.
        let mid = sx + side_w / 2 - 40;
        ui.c.rect(mid - 14, y, 28, 12, gold(ui));
        let ni = (interior as i32).clamp(0, 7);
        for i in 0..ni {
            let x = sx + 10 + i * ((side_w - 100) / ni.max(1));
            thin(ui, mid, y + 12, x + 12, y + 26, t.dim);
            ui.c.rect(x, y + 26, 24, 10, cold(ui));
        }
        let nlf = 46.min(leaves as i32);
        for i in 0..nlf {
            ui.c.rect(sx + 10 + i * ((side_w - 100) / nlf.max(1)), y + 50, 3, 8, t.up);
        }
        ui.label(sx + side_w - 84, y, "1 root", &F6X10, t.dim);
        ui.label(sx + side_w - 84, y + 26, &format!("{} interior", interior), &F6X10, t.dim);
        ui.label(sx + side_w - 84, y + 50, &format!("{} leaves", leaves), &F6X10, t.dim);
        y += 66;
        for line in [
            format!("{} rows; {} bytes a page; depth {}", s(b, "rows"), s(b, "page_size"), s(b, "depth")),
            format!("{} rows a leaf: a probe reads {} pages", n(b, "rows_per_leaf").map(number).unwrap_or_default(), s(b, "depth")),
        ] {
            ui.label_in(sx, y, side_w, &line, &F6X10, t.dim);
            y += 12;
        }
        y = wrap(ui, sx, y, side_w, &s(b, "what"), &F6X10, t.dim, 3) + 8;
    }
    ui.label(sx, y, "Branch styles, each with its rule", &F8X13, t.ink);
    y += 18;
    for st_ in styles {
        if y > at.bottom() - 30 {
            break;
        }
        let k = n(st_, "key").unwrap_or(7.0) as usize % 8;
        ui.c.rect(sx, y + 1, 10, 10, STYLE[k]);
        ui.label_in(sx + 16, y, side_w - 16, &format!("{}   {} branches, White {}", s(st_, "name"), s(st_, "n"), n(st_, "score").map(|v| format!("{:.3}", v)).unwrap_or_default()), &F8X13, t.ink);
        y = wrap(ui, sx + 16, y + 15, side_w - 16, &s(st_, "what"), &F6X10, t.dim, 3) + 4;
    }
}

// ---- Films ------------------------------------------------------------------------------------

/// "2:07" from seconds.
pub fn clock(seconds: Option<f64>) -> String {
    match seconds {
        Some(x) if x >= 0.0 => format!("{}:{:02}", (x as i64) / 60, (x as i64) % 60),
        _ => "-".into(),
    }
}

fn film_tab(ui: &mut Ui, at: Rect, doc: &Value, extra: Option<&Value>, project: &str, st: &mut State, ctl: &mut Option<String>) {
    let t = ui.t;
    let mut films: Vec<&Value> = arr(doc, "films").iter().collect();
    if let Some(e) = extra {
        films.extend(arr(e, "films").iter());
    }
    if films.is_empty() {
        ui.label_in(at.x, at.y, at.w, "No film of this project is recorded.", &F8X13, t.dim);
        return;
    }
    let total: f64 = films.iter().filter_map(|f| n(f, "seconds")).sum();
    ui.label_in(at.x, at.y, at.w, &format!("{} films, {} in all. A row is chosen to read where it is; Open plays it in this machine's own player.", films.len(), clock(Some(total))), &F8X13, t.ink);
    let foot = 70;
    let list = rect(at.x, at.y + 38, at.w, at.h - 38 - foot);
    let cols = [(0, "kind"), (130, "title"), (at.w - 430, "length"), (at.w - 360, "size"), (at.w - 286, "made"), (at.w - 140, "tells")];
    for (x, name) in cols {
        ui.label(at.x + x, at.y + 22, name, &F6X10, t.dim);
    }
    let (area, first, visible) = ui.scroll_list(list, films.len(), 20, &mut st.off[5]);
    st.film = st.film.min(films.len() - 1);
    for (k, f) in films.iter().enumerate().skip(first).take(visible) {
        let r = rect(area.x, area.y + (k - first) as i32 * 20, area.w - 2, 19);
        if k == st.film {
            ui.c.rect(r.x, r.y, r.w, r.h, blend(t.tile, gold(ui), 0.35));
        }
        let gens: Vec<String> = arr(f, "gens").iter().filter_map(|x| x.as_str().map(str::to_string)).collect();
        let tells = if gens.len() > 2 { format!("{} generations", gens.len()) } else { gens.join(", ") };
        ui.label_in(r.x + 2, r.y + 3, 124, &s(f, "kind"), &F8X13, t.dim);
        ui.label_in(r.x + 130, r.y + 3, at.w - 570, &s(f, "title"), &F8X13, t.ink);
        ui.label(r.x + at.w - 430, r.y + 3, &clock(n(f, "seconds")), &F8X13, t.ink);
        ui.label(r.x + at.w - 360, r.y + 3, &n(f, "bytes").map(|b| format!("{:.1} MB", b / 1e6)).unwrap_or_else(|| "-".into()), &F8X13, t.dim);
        ui.label_in(r.x + at.w - 286, r.y + 3, 140, &s(f, "made").replace('T', " "), &F8X13, t.dim);
        ui.label_in(r.x + at.w - 140, r.y + 3, 122, &tells, &F8X13, t.dim);
        if ui.button_hit(r) {
            st.film = k;
        }
    }
    let f = films[st.film];
    let y = at.bottom() - foot + 6;
    ui.c.hline(at.x, y - 4, at.w, t.line);
    ui.label_in(at.x, y, at.w - 220, &s(f, "title"), &F8X13, t.ink);
    ui.label_in(at.x, y + 16, at.w - 220, &s(f, "path"), &F6X10, t.dim);
    let gens: Vec<String> = arr(f, "gens").iter().filter_map(|x| x.as_str().map(str::to_string)).collect();
    if !gens.is_empty() {
        ui.label_in(at.x, y + 30, at.w - 220, &format!("tells {}", gens.join(", ")), &F6X10, t.dim);
    }
    let path = s(f, "path");
    let name = path.rsplit('/').next().unwrap_or("").to_string();
    if !name.is_empty() {
        if ui.button(rect(at.right() - 200, y, 92, 24), "Open", true) {
            *ctl = Some(format!("lineage open {} {}", project, name));
        }
        if ui.button(rect(at.right() - 100, y, 92, 24), "Show", true) {
            *ctl = Some(format!("lineage show {} {}", project, name));
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_project_without_a_games_or_a_tree_file_is_offered_neither_tab() {
        assert_eq!(tabs_of(false, false), vec![0, 1, 2, 5]);
        assert_eq!(tabs_of(true, false), vec![0, 1, 2, 3, 5]);
        assert_eq!(tabs_of(true, true), vec![0, 1, 2, 3, 4, 5]);
    }

    #[test]
    fn a_layer_that_names_every_unit_is_drawn_by_unit_whatever_groups_it_also_lists() {
        let inputs = crate::json::parse(r#"{"name":"inputs","n":1203,"groups":[{"name":"our pawns","n":64},{"name":"mobility","n":10}]}"#).unwrap();
        let dials = crate::json::parse(r#"{"name":"dials","n":3,"groups":[{"name":"target","n":2},{"name":"odds","n":1}],"labels":["w_near","near_scale","w_boat"]}"#).unwrap();
        assert!(pooled(&inputs));
        assert!(!pooled(&dials));
        assert_eq!(cell_name(&inputs, 1), "mobility");
        assert_eq!(cell_name(&dials, 1), "near_scale");
    }

    #[test]
    fn a_number_not_recorded_stays_absent_and_is_not_a_nought() {
        let v = crate::json::parse(r#"{"rel":[0.25,null,0,-1.5]}"#).unwrap();
        assert_eq!(nums(v.get("rel")), vec![Some(0.25), None, Some(0.0), Some(-1.5)]);
        assert_eq!(nums(v.get("nothing")), vec![]);
    }

    #[test]
    fn a_move_lights_the_square_it_left_and_the_square_it_reached() {
        let start = "rnbqkbnrpppppppp................................PPPPPPPPRNBQKBNR";
        let e4 = "rnbqkbnrpppppppp....................P...........PPPP.PPPRNBQKBNR";
        assert_eq!(moved(start, e4), vec![36, 52]);
        assert_eq!(moved(start, start), Vec::<usize>::new());
    }

    #[test]
    fn a_ply_is_said_as_a_score_sheet_writes_it() {
        assert_eq!(move_word(0, ""), "the start");
        assert_eq!(move_word(1, "e4"), "1. e4");
        assert_eq!(move_word(2, "e5"), "1... e5");
        assert_eq!(move_word(23, "Nf3"), "12. Nf3");
    }

    #[test]
    fn one_wild_value_does_not_set_the_chart_s_range() {
        let mut v: Vec<f64> = (0..40).map(|i| i as f64 * 0.1).collect();
        v.push(166.5);
        let (lo, hi) = robust(&v, 0.0);
        assert!(lo <= 0.0 && hi < 10.0, "{} {}", lo, hi);
        // Every value the same: still a range, and the value that means no better is inside it.
        let (lo, hi) = robust(&[0.5, 0.5], 0.5);
        assert!(lo <= 0.5 && hi >= 0.5);
        assert_eq!(robust(&[], 2.0), (1.0, 3.0));
    }

    #[test]
    fn a_film_s_length_reads_as_minutes_and_seconds() {
        assert_eq!(clock(Some(127.4)), "2:07");
        assert_eq!(clock(None), "-");
    }

    #[test]
    fn the_colour_chart_s_ends_differ_and_a_nought_is_the_tile() {
        let mut px = vec![0u8; 16 * 16 * 4];
        let mut c = crate::draw::Canvas::new(&mut px, 16, 16);
        let mut us = crate::ui::UiState::default();
        let ui = Ui::begin(&mut c, crate::draw::LIGHT, &[], &mut us);
        assert_eq!(heat(&ui, 0.0, false), ui.t.tile);
        assert_eq!(heat(&ui, 0.0, true), ui.t.tile);
        assert_ne!(heat(&ui, 1.0, true), heat(&ui, -1.0, true));
        assert_ne!(heat(&ui, 0.5, false), heat(&ui, 1.0, false));
        // Past the scale is the strongest colour, not a wrapped one.
        assert_eq!(heat(&ui, 5.0, false), heat(&ui, 1.0, false));
    }

    #[test]
    fn a_page_with_no_queue_says_so_and_draws_nothing_else() {
        let mut px = vec![0u8; 400 * 200 * 4];
        let mut c = crate::draw::Canvas::new(&mut px, 400, 200);
        let mut us = crate::ui::UiState::default();
        let mut ui = Ui::begin(&mut c, crate::draw::LIGHT, &[], &mut us);
        let mut st = State::default();
        let mut ctl = None;
        if std::env::var("ORRERY_LINEAGE").is_err() {
            draw(&mut ui, rect(0, 0, 400, 200), None, &mut st, &mut ctl);
            assert_eq!(ctl, None);
            assert_eq!(st.tab, 0);
        }
    }
}
