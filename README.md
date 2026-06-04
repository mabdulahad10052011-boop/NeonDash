# NeonDash
A modern Geometry Dash-inspired rhythm platformer with neon graphics, smooth gameplay, mobile touch controls, and PC keyboard support.
# 🎮 Neon Dash — Geometry Platformer

<div align="center">

![Neon Dash Banner](https://img.shields.io/badge/NEON-DASH-00FFFF?style=for-the-badge&labelColor=000000)
![Version](https://img.shields.io/badge/version-1.0.0-FF00FF?style=for-the-badge&labelColor=000000)
![Platform](https://img.shields.io/badge/platform-Web%20%7C%20Mobile%20%7C%20Desktop-FFD700?style=for-the-badge&labelColor=000000)
![License](https://img.shields.io/badge/license-MIT-00FF88?style=for-the-badge&labelColor=000000)

**A Geometry Dash-inspired neon platformer built entirely in vanilla HTML5 Canvas.**  
Auto-running cube, portals, glowing obstacles, unlockable skins, and achievements — all in a single file.

</div>

---

## 📸 Features at a Glance

- 🎨 **Neon visual style** with parallax star fields, glowing obstacles, and beat-synced screen flash
- 💀 **4 difficulty modes** — Easy, Normal, Hard, Extreme
- 🌀 **Portals** — gravity flip, speed up/down, teleport
- 🏆 **Achievements system** with 10 unlockable achievements
- 🎨 **8 cube skins** purchasable with in-game coins
- 💾 **Persistent save** via `localStorage` (score, coins, skins, achievements)
- 📱 **Fully responsive** — keyboard on PC, tap controls on mobile
- 🔄 **Checkpoints** in Easy mode
- ⚡ **60 FPS** optimized canvas rendering

---

## 🕹️ Controls

### PC
| Key | Action |
|-----|--------|
| `Space` | Jump |
| `↑ Arrow Up` | Jump |
| `Escape` | Pause / Resume |

### Mobile
| Gesture | Action |
|---------|--------|
| Tap anywhere | Jump |
| Tap pause button (top-right) | Pause / Resume |

> **Double Jump:** Tap/press again while airborne for a second jump.

---

## 🎮 How to Play

1. Your cube moves **automatically** — you control only jumping.
2. **Avoid** spikes `▲`, ceiling spikes, rotating obstacles, and walls.
3. **Collect** coins `●` (+10 pts) and gems `◆` (+25 pts).
4. **Enter portals** to flip gravity, change speed, or teleport.
5. **Reach the FINISH** line to complete the level.
6. **Easy mode** has checkpoints `⚑` — you respawn from the last one you touched.
7. Complete levels to earn coins and unlock harder difficulties.

---

## 🌈 Difficulty Modes

| Mode | Speed | Checkpoints | Obstacle Density |
|------|-------|-------------|-----------------|
| 😊 Easy | Slow (4) | ✅ Yes | Low |
| 😐 Normal | Medium (5.5) | ❌ No | Medium |
| 😤 Hard | Fast (7) | ❌ No | High |
| 💀 Extreme | Very Fast (9) | ❌ No | Brutal |

---

## 🌀 Portal Types

| Portal Color | Effect |
|-------------|--------|
| 🟢 Green (`FAST`) | Increases player speed |
| 🟠 Orange (`SLOW`) | Decreases player speed |
| 🟣 Pink (`FLIP`) | Flips gravity upside-down |
| 🟡 Yellow (`TELE`) | Teleport portal |

---

## 🎨 Cube Skins

Skins are purchased using coins collected during gameplay.

| Skin | Cost | Color |
|------|------|-------|
| Default | Free | Cyan |
| Flame 🔴 | 20 🪙 | Red-Orange |
| Neon 🟣 | 30 🪙 | Magenta |
| Gold 🟡 | 50 🪙 | Gold |
| Ghost ⬜ | 40 🪙 | Translucent White |
| Matrix 🟩 | 60 🪙 | Bright Green |
| Blood ❤️ | 80 🪙 | Crimson |
| Rainbow 🌈 | 100 🪙 | Cycling HSL |

---

## 🏆 Achievements

| Achievement | Description |
|-------------|-------------|
| ⬆️ First Jump | Jump for the first time |
| 🪙 Coin Collector | Collect your first coin |
| 💎 Gem Hunter | Collect your first gem |
| 😊 Beginner | Complete Easy mode |
| 😐 Normal Gamer | Complete Normal mode |
| 😤 Hardcore | Complete Hard mode |
| 💀 God Mode | Complete Extreme mode |
| 💯 Century | Score 100 points |
| 🎰 High Roller | Score 500 points |
| 👗 Fashionista | Unlock a cube skin |

---

## 🏅 Rank System

Your performance is graded at the end of each level:

| Rank | Condition |
|------|-----------|
| **S** 🏆 | 5+ gems collected |
| **A** 🥇 | 10+ coins collected |
| **B** 🥈 | Score ≥ 200 |
| **C** 🥉 | Completed the level |

---

## 🛠️ Technical Details

### Stack
- **Language:** Vanilla JavaScript (ES6+)
- **Rendering:** HTML5 Canvas 2D API
- **Storage:** `localStorage` for persistent saves
- **Styling:** Inline CSS (single-file, no dependencies)
- **Framework:** None — zero dependencies

### Architecture

```
index.html (single file)
├── <canvas>              — Game rendering surface
├── <div id="ui">         — HUD overlay (coins, gems, score, progress)
├── <div id="screen">     — All menu screens (main, play, pause, death, win)
└── <script>
    ├── Game Loop          — requestAnimationFrame with update/render split
    ├── Level Builder      — Procedural section generator per difficulty
    ├── Physics Engine     — Gravity, collision detection, gravity flip
    ├── Particle System    — Burst particles for jumps, deaths, collects
    ├── Portal System      — Speed/gravity/teleport portal handlers
    ├── Achievement System — Unlock + toast notification system
    ├── Skin System        — Coin-gated unlockable skins
    └── Save System        — localStorage persistence
```

### Performance
- Canvas cleared and fully redrawn each frame
- Off-screen objects culled (`sx < -200 || sx > W+200`)
- Particle array filtered each frame by remaining life
- Target: **60 FPS** on modern browsers

---

## 🚀 Getting Started

### Option 1 — Open directly in browser

No build step needed. Just open the HTML file:

```bash
# Clone or download the project
open index.html
# or
start index.html   # Windows
```

### Option 2 — Serve locally

```bash
# Using Python
python3 -m http.server 8080

# Using Node.js / npx
npx serve .

# Then visit
http://localhost:8080
```

### Option 3 — Deploy to the web

Drop the single `index.html` file into any static host:

- [GitHub Pages](https://pages.github.com/)
- [Netlify Drop](https://app.netlify.com/drop)
- [Vercel](https://vercel.com/)
- [Cloudflare Pages](https://pages.cloudflare.com/)

---

## 📁 Project Structure

```
neon-dash/
└── index.html      ← Entire game (HTML + CSS + JS, single file)
└── README.md       ← This file
```

---

## 🔧 Customization

### Change game speed

```js
const speed = difficulty === 'easy' ? 4
            : difficulty === 'normal' ? 5.5
            : difficulty === 'hard' ? 7
            : 9;  // extreme
```

### Change jump force

```js
const JUMP_VEL = -13.5;   // more negative = higher jump
const GRAVITY  = 0.6;     // higher = falls faster
```

### Change level length

```js
const levelLen = 12000;   // increase for a longer level
```

### Add a new skin

```js
{id: 8, name: 'Ice', color: '#AAEEFF', shape: 'cube', cost: 45, emoji: '🧊'},
```

---

## 📱 Browser Compatibility

| Browser | Support |
|---------|---------|
| Chrome 80+ | ✅ Full |
| Firefox 75+ | ✅ Full |
| Safari 13+ | ✅ Full |
| Edge 80+ | ✅ Full |
| Mobile Chrome | ✅ Full |
| Mobile Safari | ✅ Full |

> Requires HTML5 Canvas and ES6 support. No WebGL needed.

---

## 🐛 Known Limitations

- Audio/music is not included (visual beat-sync only — add your own via Web Audio API)
- Level layout is procedurally generated per run, not hand-crafted
- Leaderboard is local only (no backend) — extend with a service like Firebase for global scores
- `localStorage` may be unavailable in some sandboxed iframe environments

---

## 🗺️ Roadmap

- [ ] Web Audio API soundtrack with beat detection
- [ ] Hand-crafted named levels (Level 1, Level 2, etc.)
- [ ] Online leaderboard via Firebase / Supabase
- [ ] Level editor
- [ ] More obstacle types (laser beams, gravity rings)
- [ ] Ship / UFO game mode (Geometry Dash style)
- [ ] PWA support for offline play on mobile

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 🙏 Acknowledgements

Inspired by [Geometry Dash](https://www.robtopgames.com/) by RobTop Games.  
Built with vanilla HTML5 Canvas — no libraries, no build tools, just the web platform.

---

<div align="center">
Made with ❤️ and neon lights
</div>
