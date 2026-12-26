# A queue's starting files

The three files a queue needs, as the grove fleet ran them in December 2026, with this computer's paths left as `{{WORDS}}`:

| file | what it holds |
|---|---|
| `config.json` | who works (one machine, this one; three examples on the bench) and how the keeper runs |
| `plan.json` | what treadcore trains: census settings, seeds, where promotions go, the GPU islands |
| `parliament/plan.json` | Parliament Chess's generation chain and its limit (`continue.max`) |

Don't copy them by hand. This fills in the words and refuses to write over a queue that is already there:

```sh
python3 tools/queue-setup.py QUEUE init
```

[docs/getting-started.md](../../docs/getting-started.md) walks through every key, and the console's **Settings → Setup** page does the same steps with buttons.
