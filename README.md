# Couple Games

Seven live games for two, played in the browser. Nothing to install. Start a room, send your partner the 4 letter code or the invite link.

Live at https://victorakinode.org/games/

- `knowmebetter.html`: Know Me Better, a couples quiz (edit the QUESTIONS list to make it yours)
- `words.html`: Word Duel, same nine letters and one clock, most real words wins (dictionary in `words.txt`)
- `xando.html`: X and O
- `four.html`: Four in a Row
- `wordle.html`: Wordle Duel, the same hidden word for both, fewest guesses wins
- `meld.html`: Mind Meld, type a word at the same time until you match
- `draw.html`: Draw and Guess, one draws, the other guesses, you swap each round
- `index.html`: the games menu

On victorakinode.org the games send their messages through the site's own relay (`relay.js` and `/relay/`), so two phones on different networks can play. Anywhere else (for example GitHub Pages) they fall back to PeerJS, which only works reliably on the same network.

`tools/gbuild.py` regenerates `four`, `meld`, `wordle`, `draw` and the menu from one shared base (`xando.html`), so the look and room flow stay identical. Edit the game logic in `tools/games_def.py`, then run `python tools/gbuild.py`.
