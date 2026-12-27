# Sources

| Claim ID | Exact claim | Source URL | Publisher | Status |
| --- | --- | --- | --- | --- |
| c1 | Platform games let you jump for a short time after you leave a ledge, and it is called coyote time. | https://maddymakesgames.com/articles/celeste_and_forgiveness/index.html | Maddy Thorson, creator of Celeste | verified; the article says these are known techniques, not Celeste's own |
| c2 | The name comes from the coyote of the Road Runner cartoons. | https://gamerant.com/celeste-coyote-time-mechanic-platforming-impact-hidden-mechanics/ | Game Rant | verified, one secondary source |
| c3 | That coyote runs off cliffs, takes steps on thin air and falls only when he notices. | https://en.wikipedia.org/wiki/Cartoon_physics | Wikipedia, quoting Paul Krugman, New York Times, 2003-10-14 | verified |
| c4 | In Celeste the window is 0.1 s (`JumpGraceTime = 0.1f`). | https://github.com/NoelFB/Celeste/blob/master/Source/Player/Player.cs | the player code its makers published | verified |
| c5 | A blink lasts 0.1 to 0.4 s, so 0.1 s is a quick one. | https://bionumbers.hms.harvard.edu/bionumber.aspx?id=100706 | BioNumbers, Harvard Medical School | verified |
| c6 | A jump pressed and held just before landing happens on the frame you land. | same as c1 | Maddy Thorson | verified |
| c7 | If you hit your head on a corner while jumping, the game moves you around it, by up to 4 pixels (`UpwardCornerCorrection = 4`). | same as c1 and c4 | Maddy Thorson; the published code | verified |
| c8 | Celeste is very difficult, and "it wants you to succeed". | same as c1 | Maddy Thorson | verified, exact words |

Neon White is another game with it, 0.3 s: https://dgmiwiki.wpi.edu/mechanic/coyote_time (WPI). "So many video games" gives no number,
because we found no count.

Some pages say five frames for Celeste. The code says 0.1 s, about six frames at 60 a second, and how many of them accept
a press depends on how the timer is counted down, so the reel says "about a tenth of a second" and no frame count.

Our own drawings: the hero, the coyote (four legs and a red scarf, not the Warner Bros. character) and every level. The code on
the monitor is a plain-words version of the rule, not Celeste's code. The death counter is a joke, not a statistic.
The bar that empties is slowed down about five times.
