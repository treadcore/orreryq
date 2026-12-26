//! Every command of the window, as a table: what the menu bar shows.
//!
//! Paul, 28 October: "can you make the entire menu of all buttons and goto
//! screen command spawn like a big new from the menus. all options and paths
//! should be in the menu as well." Each row is a menu, a title, a Command key
//! to show, and what it does. A menu item's number is its row; the platform
//! (mac.rs) reports a pick as `Input::Menu(row)`, and main.rs does it.
//!
//! A COMMAND DOES WHAT ITS BUTTON DOES, AND NO MORE. Nothing here goes round
//! a confirmation: a recipe or a join opens the same typed-name screen its
//! button opens; stopping or shutting the fleet down goes to the Queue with
//! the button armed, waiting for its second press. A command that needs a
//! selection (a Lab verb, a machine) acts on what is selected.

use crate::nav::{Chapter, View};

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Cmd {
    /// Go to a view: the page it last showed.
    Go(View),
    /// A chapter, as its tab and its Command digit go: the page it last showed.
    Chapter(Chapter),
    /// A page: its view and the view's own number, as route.rs's table has them. The view used to
    /// be guessed from the number ("6 | 7 => Settings, _ => Results"), and only six of the
    /// twenty-one numbers had an item at all.
    Page(View, usize),
    /// The Sessions grid (no tile enlarged).
    Grid,
    /// A key for the Lab, as if pressed there: its verbs, and Command-A.
    LabKey(char, bool),
    /// A fleet-queue.py command, run as the Queue's buttons run them.
    Queue(&'static str),
    /// The Queue's button, armed: Collect results and stop now.
    ArmStop,
    /// The Queue's button, armed: Shut the fleet down.
    ArmShutdown,
    /// The Results' button, armed: Do it now (sync, promote, push).
    ArmNow,
    /// A run asked for, as the Runs page's buttons ask.
    Run(&'static str),
    /// The Machines view's, on the selected machine.
    Probe,
    ProbeAll,
    Join,
    Apply(&'static str),
    /// A document in docs/, opened by the system.
    Doc(&'static str),
    /// The platform's own: kept as rows so the table is the whole menu.
    Quit,
    Minimize,
    Close,
    Separator,
}

/// (menu, title, Command key shown, what it does). Order is the menus'.
pub const MENU: &[(&str, &str, &str, Cmd)] = &[
    ("Orrery", "Quit Orrery", "q", Cmd::Quit),
    // ---- the screens
    // The chapters, by their Command digit, then every page, chapter by chapter, in route.rs's
    // order (24 November: the menu is one of the four lists that disagreed; a test holds it to the
    // table now).
    ("View", "Machines", "1", Cmd::Chapter(Chapter::Machines)),
    ("View", "Projects", "2", Cmd::Chapter(Chapter::Projects)),
    ("View", "Queue", "3", Cmd::Chapter(Chapter::Queue)),
    ("View", "Results", "4", Cmd::Chapter(Chapter::Results)),
    ("View", "Watch", "5", Cmd::Chapter(Chapter::Watch)),
    ("View", "Fleet", "6", Cmd::Chapter(Chapter::Fleet)),
    ("View", "Settings", "7", Cmd::Chapter(Chapter::Settings)),
    ("View", "-", "", Cmd::Separator),
    ("View", "Machines: Machines", "", Cmd::Page(View::Machines, 0)),
    ("View", "Machines: Media", "", Cmd::Page(View::Media, 0)),
    ("View", "Machines: Storage", "", Cmd::Page(View::Storage, 0)),
    ("View", "Machines: Bench", "", Cmd::Page(View::Bench, 0)),
    ("View", "Machines: Firmware", "", Cmd::Page(View::Firmware, 0)),
    ("View", "Machines: Heat", "", Cmd::Page(View::Heat, 0)),
    ("View", "-", "", Cmd::Separator),
    ("View", "Projects: Projects", "", Cmd::Page(View::Projects, 0)),
    ("View", "-", "", Cmd::Separator),
    ("View", "Queue: Fleet", "", Cmd::Page(View::Queue, 0)),
    ("View", "Queue: Dashboard", "", Cmd::Page(View::Queue, 21)),
    ("View", "Queue: Runs", "", Cmd::Page(View::Queue, 1)),
    ("View", "Queue: Board", "", Cmd::Page(View::Pipeline, 0)),
    ("View", "Queue: Flow", "", Cmd::Page(View::Pipeline, 1)),
    ("View", "Queue: Timeline", "", Cmd::Page(View::Pipeline, 2)),
    ("View", "Queue: Queued", "", Cmd::Page(View::Pipeline, 3)),
    ("View", "Queue: Values", "", Cmd::Page(View::Pipeline, 4)),
    ("View", "Queue: Blame", "", Cmd::Page(View::Pipeline, 5)),
    ("View", "Queue: Lineup", "", Cmd::Page(View::Pipeline, 6)),
    ("View", "Queue: Hit Parade", "", Cmd::Page(View::Pipeline, 7)),
    ("View", "-", "", Cmd::Separator),
    ("View", "Results: Candidates", "", Cmd::Page(View::Results, 5)),
    ("View", "Results: Found", "", Cmd::Page(View::Results, 2)),
    ("View", "Results: Net", "", Cmd::Page(View::Results, 3)),
    ("View", "Results: Nets", "", Cmd::Page(View::Results, 13)),
    ("View", "Results: Growth", "", Cmd::Page(View::Results, 14)),
    ("View", "Results: Generations", "", Cmd::Page(View::Results, 18)),
    ("View", "Results: Lineage", "", Cmd::Page(View::Results, 20)),
    ("View", "Results: Recordings", "", Cmd::Page(View::Results, 15)),
    ("View", "Results: Montage", "", Cmd::Page(View::Results, 16)),
    ("View", "Results: Videos", "", Cmd::Page(View::Results, 17)),
    ("View", "Results: Algorhythm", "", Cmd::Page(View::Results, 8)),
    ("View", "Results: Personas", "", Cmd::Page(View::Results, 10)),
    ("View", "Results: Gauntlet", "", Cmd::Page(View::Results, 12)),
    ("View", "Results: Flags", "", Cmd::Page(View::Results, 4)),
    ("View", "-", "", Cmd::Separator),
    ("View", "Watch: Lab", "", Cmd::Page(View::Lab, 0)),
    ("View", "Watch: Sessions", "", Cmd::Page(View::Sessions, 0)),
    ("View", "Watch: Sessions Grid", "", Cmd::Grid),
    ("View", "-", "", Cmd::Separator),
    ("View", "Fleet: Orchestrate", "", Cmd::Page(View::Fleet, 0)),
    ("View", "Fleet: Chat", "", Cmd::Page(View::Chat, 0)),
    ("View", "-", "", Cmd::Separator),
    ("View", "Settings: Setup", "", Cmd::Page(View::Settings, 22)),
    ("View", "Settings: Keeper", "", Cmd::Page(View::Settings, 6)),
    ("View", "Settings: After a cut", "", Cmd::Page(View::Settings, 19)),
    ("View", "Settings: Long run", "", Cmd::Page(View::Settings, 9)),
    ("View", "Settings: Ranges", "", Cmd::Page(View::Settings, 11)),
    ("View", "Settings: Commits", "", Cmd::Page(View::Settings, 7)),
    // ---- the Lab's verbs, on the selected nodes
    ("Lab", "Select All Nodes", "a", Cmd::LabKey('a', true)),
    ("Lab", "-", "", Cmd::Separator),
    ("Lab", "Observe", "", Cmd::LabKey('o', false)),
    ("Lab", "Control", "", Cmd::LabKey('c', false)),
    ("Lab", "Terminal", "", Cmd::LabKey('t', false)),
    ("Lab", "Exchange Files", "", Cmd::LabKey('e', false)),
    ("Lab", "Send", "", Cmd::LabKey('s', false)),
    ("Lab", "Message", "", Cmd::LabKey('m', false)),
    ("Lab", "-", "", Cmd::Separator),
    ("Lab", "Run...", "", Cmd::LabKey('r', false)),
    ("Lab", "Scene...", "", Cmd::LabKey('S', false)),
    ("Lab", "Snapshot", "", Cmd::LabKey('k', false)),
    ("Lab", "Power...", "", Cmd::LabKey('p', false)),
    // ---- the fleet's queue
    ("Fleet", "Sync Now", "", Cmd::Queue("sync")),
    ("Fleet", "Do It Now: Sync, Promote, Push...", "", Cmd::ArmNow),
    ("Fleet", "Resume the Queue", "", Cmd::Queue("resume")),
    ("Fleet", "Stop Adding", "", Cmd::Queue("stop-adding")),
    ("Fleet", "Resume Adding", "", Cmd::Queue("resume-adding")),
    ("Fleet", "-", "", Cmd::Separator),
    ("Fleet", "Auto Mode On", "", Cmd::Queue("auto on")),
    ("Fleet", "Auto Mode Off", "", Cmd::Queue("auto off")),
    ("Fleet", "Rotation On", "", Cmd::Queue("rotation on")),
    ("Fleet", "Rotation Off", "", Cmd::Queue("rotation off")),
    // Regulate temperature (heat.rs, the Hearth): off and advise from here, as from the Fleet page.
    // Act is not a menu item: it is set on Heat, Hearth, beside what it does.
    ("Fleet", "Regulate Temperature: Advise", "", Cmd::Queue("hearth mode advise")),
    ("Fleet", "Regulate Temperature: Off", "", Cmd::Queue("hearth mode off")),
    ("Fleet", "-", "", Cmd::Separator),
    ("Fleet", "Acknowledge All Flags", "", Cmd::Queue("ack all --by operator")),
    ("Fleet", "-", "", Cmd::Separator),
    ("Fleet", "Collect Results and Stop Now...", "", Cmd::ArmStop),
    ("Fleet", "Shut the Fleet Down...", "", Cmd::ArmShutdown),
    // ---- runs, as the Runs page asks them
    ("Runs", "Train a Transform", "", Cmd::Run("new patch")),
    ("Runs", "SPSA (search; result adopted)", "", Cmd::Run("new spsa")),
    ("Runs", "Tune (search; result adopted)", "", Cmd::Run("new tune")),
    ("Runs", "Census of @best", "", Cmd::Run("new census trial=@best name=best")),
    ("Runs", "-", "", Cmd::Separator),
    ("Runs", "Parts", "", Cmd::Run("new parts")),
    ("Runs", "Switches", "", Cmd::Run("new switches")),
    ("Runs", "Round Robin", "", Cmd::Run("new roundrobin")),
    ("Runs", "Record", "", Cmd::Run("new record")),
    ("Runs", "-", "", Cmd::Separator),
    ("Runs", "Gauntlet", "", Cmd::Run("new gauntlet")),
    ("Runs", "Train (days)", "", Cmd::Run("new train")),
    ("Runs", "School (days)", "", Cmd::Run("new school")),
    ("Runs", "Clips (this Mac)", "", Cmd::Run("new clips host=mac")),
    ("Runs", "-", "", Cmd::Separator),
    ("Runs", "Families Again", "", Cmd::Run("new families")),
    ("Runs", "Promote the Strongest Now", "", Cmd::Run("new promote candidate=@strongest")),
    // ---- machines, the selected one
    ("Machines", "Probe Selected", "", Cmd::Probe),
    ("Machines", "Probe All", "", Cmd::ProbeAll),
    ("Machines", "Add a Machine...", "", Cmd::Go(View::Machines)),
    ("Machines", "Join Selected...", "", Cmd::Join),
    ("Machines", "-", "", Cmd::Separator),
    ("Machines", "Apply: Make It a Fleet Node...", "", Cmd::Apply("fleet-node")),
    ("Machines", "Apply: CUDA...", "", Cmd::Apply("cuda-node")),
    ("Machines", "Apply: The Login Banner...", "", Cmd::Apply("fleet-login")),
    ("Machines", "Apply: Let the Fleet Power It Off...", "", Cmd::Apply("poweroff")),
    // ---- the window
    ("Window", "Minimize", "m", Cmd::Minimize),
    ("Window", "Close Window", "w", Cmd::Close),
    // ---- the documents
    ("Help", "The Double Report: the Whole Line, and the Guide", "", Cmd::Doc("docs/double-lab-report.html")),
    ("Help", "Orrery User Guide", "", Cmd::Doc("docs/user-guide.html")),
    ("Help", "Getting Started", "", Cmd::Doc("docs/getting-started.md")),
    ("Help", "Fleet Training", "", Cmd::Doc("docs/fleet-train.md")),
    ("Help", "Mac Applications (lab report)", "", Cmd::Doc("docs/mac-app-lab-report.md")),
    ("Help", "From Cargo to AppKit (lab report)", "", Cmd::Doc("docs/appkit-gui-lab-report.md")),
];

/// The menus in order, each once: the table read for the platform.
pub fn menu_titles() -> Vec<&'static str> {
    let mut out: Vec<&str> = Vec::new();
    for (m, ..) in MENU {
        if !out.contains(m) {
            out.push(m);
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_page_is_in_the_menu_once_under_its_own_name_and_every_chapter_has_its_digit() {
        for p in crate::route::PAGES {
            let rows: Vec<&&str> = MENU.iter().filter(|(_, _, _, c)| *c == Cmd::Page(p.view, p.n)).map(|(_, l, _, _)| l).collect();
            assert_eq!(rows.len(), 1, "{} {}: {} menu items", p.chapter.title(), p.key, rows.len());
            assert_eq!(*rows[0], format!("{}: {}", p.chapter.title(), p.key));
        }
        for row in MENU {
            if let Cmd::Page(v, n) = row.3 {
                assert!(crate::route::Route { view: v, n }.page().is_some(), "{} is not a page in route.rs", row.1);
            }
        }
        for (i, c) in Chapter::ALL.iter().enumerate() {
            let digit = (i + 1).to_string();
            assert!(MENU.iter().any(|(_, _, k, x)| *x == Cmd::Chapter(*c) && *k == digit), "{:?} is not Command-{}", c, digit);
        }
    }

    #[test]
    fn every_run_kind_is_in_the_menus() {
        for kind in ["spsa", "tune", "census", "parts", "switches", "roundrobin", "record", "gauntlet", "train", "school", "clips", "families", "promote"] {
            assert!(
                MENU.iter().any(|(_, _, _, c)| matches!(c, Cmd::Run(v) if v.split_whitespace().nth(1) == Some(kind))),
                "run {} has no menu item",
                kind
            );
        }
    }

    #[test]
    fn a_menu_is_not_split_and_a_key_is_not_given_twice() {
        let titles = menu_titles();
        let mut last = 0;
        for (m, ..) in MENU {
            let i = titles.iter().position(|t| t == m).unwrap();
            assert!(i >= last, "menu {} comes back after another", m);
            last = i;
        }
        let keys: Vec<&str> = MENU.iter().map(|(_, _, k, _)| *k).filter(|k| !k.is_empty()).collect();
        for k in &keys {
            assert_eq!(keys.iter().filter(|x| x == &k).count(), 1, "Command-{} twice", k);
        }
    }
}
