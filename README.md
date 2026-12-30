# rocketlauncher.space

Interactive simulators and research on the three-body problem. Everything runs in the browser, in English and Russian.

**[Open the site](https://rocketlauncher.space/)**

![Chaos map of the three-body problem](img/og-ships.jpg)

## What is here

- **[CR3BP simulator](https://rocketlauncher.space/simulator)** (`cr3bp.html`): 3D spacecraft trajectories in the circular restricted three-body problem of the Earth and the Moon. Lagrange points, halo orbits, free return, thrust, trajectory comparison, Verlet and Euler integrators.
- **[A Million Ships](https://rocketlauncher.space/millionships.html)** (`millionships.html`): a chaos map where every pixel is a ship and the GPU computes its fate.
- **[Numerical experiments](https://rocketlauncher.space/experiments.html)** (`experiments.html`): seven experiments that validate the model and the integrators.
- **Efficiency of Low-Thrust Gravity Assist**, preprint: [English](https://rocketlauncher.space/LTGA_en.pdf), [Russian](https://rocketlauncher.space/LTGA_ru.pdf).

## How it is built

Plain HTML, CSS and JavaScript, with no build step. The simulator draws with [three.js](https://threejs.org/), the chaos map computes in WebGL. The home page is `main.html`.

Every push to `main` is checked by `.github/check_site.py` and then published to the site. To run the check yourself:

```bash
python3 -I .github/check_site.py
```

## По-русски

Симуляторы и исследования по задаче трёх тел: 3D-симулятор полётов между Землёй и Луной, карта хаоса из миллиона кораблей, численные эксперименты и препринт о гравитационном манёвре с малой тягой. Всё работает прямо в браузере: [rocketlauncher.space](https://rocketlauncher.space/?lang=ru).

## Contact

Alexander Kliuchnikov (Александр Ключников): [Telegram](https://t.me/alexklyuch), [kliuchnikov.av@phystech.edu](mailto:kliuchnikov.av@phystech.edu)
