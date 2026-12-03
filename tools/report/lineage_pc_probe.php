<?php
declare(strict_types=1);

// lineage_pc_probe.php CHESS_ROOT: the probe positions for tools/report/lineage_pc.py, as JSON on stdout.
//
// The probe is the six classic miniatures the chess repository keeps (src/Server/Classics.php): every
// position of every game, 113 in all. For each: which of the net's 1,203 switches are on (Sensors v2,
// from the side to move), every legal move's index in the policy head, and which one history played.
// A position's switches do not depend on the net, so they are computed once here, by the game's own
// engine, and every generation's net is then run over them in Python. THE ENGINE IS NOT PORTED: a second
// implementation of the sensors would be a second thing that can be wrong about what the net sees.

if ($argc < 2 || !is_file($argv[1] . '/src/autoload.php')) {
    fwrite(STDERR, "usage: php lineage_pc_probe.php CHESS_ROOT\n");
    exit(2);
}
require $argv[1] . '/src/autoload.php';

use Parliament\AI\Sensors;
use Parliament\Engine\Game;
use Parliament\Server\Classics;

$out = [];
foreach (Classics::GAMES as $key => $meta) {
    $g = new Game();
    foreach (Classics::moves($key) as $ply => $san) {
        $p = $g->pos;
        $m = $g->parse($san);
        if ($m === null) {
            fwrite(STDERR, "$key: $san is not legal at ply $ply\n");
            exit(1);
        }
        $legal = [];
        $played = -1;
        foreach ($p->legalMoves() as $i => $lm) {
            $legal[] = [Sensors::moveIndex($p, $lm), Game::san($p, $lm)];
            if ($lm === $m) {
                $played = $i;
            }
        }
        // The winner's moves are the ones history is remembered for; the loser's are the mistakes.
        $whiteWon = str_ends_with(trim($meta['moves']), '#') && (count(Classics::moves($key)) % 2 === 1);
        $out[] = [
            'game' => $key, 'title' => $meta['title'], 'ply' => $ply, 'side' => $p->side,
            'winner' => ($p->side === 1) === $whiteWon,
            'features' => Sensors::features($p), 'legal' => $legal, 'played' => $played, 'san' => $san,
        ];
        $g->playInt($m);
    }
}
echo json_encode(['inputs' => Sensors::INPUTS, 'moves' => Sensors::MOVES, 'positions' => $out]);
