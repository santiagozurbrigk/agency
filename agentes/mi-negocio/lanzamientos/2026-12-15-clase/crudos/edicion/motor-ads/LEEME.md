# Copia del motor de reels, para los anuncios de adquisición

`agentes/CLAUDE.md` dice que nada de lo que está dentro de `.claude/skills/` se
toca: Limitless lo sobrescribe en cada `git pull upstream main`. Los arreglos
que necesitan los 22 anuncios son al motor, así que el motor se copia acá y se
edita la copia, igual que se hizo con `motor-vsl`.

Copiado de `.claude/skills/editar-reel` (`motor/src`, `motor/package.json`,
`scripts/render.mjs`, `scripts/comun.mjs`). `node_modules` es un enlace al del
skill, que ya está instalado.

Lo que cambia respecto del original está comentado en cada archivo.
