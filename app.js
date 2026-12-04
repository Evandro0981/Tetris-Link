(() => {
  'use strict';

  /* =========================================================
     1. FUNDO PONTILHADO SUTIL (DITHER MATRIX)
  ========================================================= */
  const bgCanvas = document.getElementById('dither-canvas');
  if (bgCanvas) {
    const ctx = bgCanvas.getContext('2d');
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let width = 0;
    let height = 0;
    let frameReq = null;

    function resizeBg() {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = window.innerWidth;
      height = window.innerHeight;
      bgCanvas.width = Math.floor(width * dpr);
      bgCanvas.height = Math.floor(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      if (reducedMotion) renderBg(0);
    }

    function renderBg(ts) {
      ctx.clearRect(0, 0, width, height);
      const step = 14;
      const t = ts * 0.00055;
      ctx.fillStyle = '#82aaff';

      for (let y = 0; y < height; y += step) {
        for (let x = 0; x < width; x += step) {
          const wave = Math.sin(x * 0.012 + y * 0.014 - t) * 0.5 + 0.5;
          const checker = ((x / step + y / step) % 2 === 0) ? 0.85 : 0.45;
          const alpha = wave * checker * 0.28;
          if (alpha > 0.05) {
            ctx.globalAlpha = alpha;
            ctx.fillRect(x, y, 2, 2);
          }
        }
      }
      ctx.globalAlpha = 1;
      if (!reducedMotion) {
        frameReq = requestAnimationFrame(renderBg);
      }
    }

    resizeBg();
    window.addEventListener('resize', resizeBg);
    if (!reducedMotion) {
      frameReq = requestAnimationFrame(renderBg);
    }
    document.addEventListener('visibilitychange', () => {
      if (reducedMotion) return;
      if (document.hidden && frameReq) {
        cancelAnimationFrame(frameReq);
        frameReq = null;
      } else if (!document.hidden && !frameReq) {
        frameReq = requestAnimationFrame(renderBg);
      }
    });
  }

  /* =========================================================
     2. MENU MOBILE
  ========================================================= */
  const menuToggle = document.getElementById('menu-toggle');
  const mobileNav = document.getElementById('mobile-nav');
  if (menuToggle && mobileNav) {
    menuToggle.addEventListener('click', () => {
      const expanded = menuToggle.getAttribute('aria-expanded') === 'true';
      menuToggle.setAttribute('aria-expanded', String(!expanded));
      mobileNav.hidden = expanded;
    });
    mobileNav.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => {
        menuToggle.setAttribute('aria-expanded', 'false');
        mobileNav.hidden = true;
      });
    });
  }

  /* =========================================================
     3. SIMULADOR INTERATIVO 2VS2 (TETRALINK)
  ========================================================= */
  const COLS = 10;
  const ROWS = 20;
  const CELL = 16;
  const ATTACK_COLOR = '#707070';
  const POINTS_MAP = { 1: 40, 2: 100, 3: 300, 4: 1200 };
  const LINE_LABELS = {
    1: { text: 'LINHA COMPLETA!', color: '#f1e60d' },
    2: { text: 'LINHA DUPLA!', color: '#6cc6d9' },
    3: { text: 'LINHA TRIPLA!', color: '#f07e13' },
    4: { text: 'TETRIS!', color: '#65b32e' }
  };

  const TETROMINOS = {
    T: { shape: [[0, 0], [-1, 0], [1, 0], [0, -1]], color: '#7b217f' },
    O: { shape: [[0, 0], [0, -1], [1, 0], [1, -1]], color: '#f1e60d' },
    J: { shape: [[0, 0], [0, -1], [0, 1], [-1, 1]], color: '#204b9b' },
    L: { shape: [[0, 0], [0, -1], [0, 1], [1, 1]], color: '#f07e13' },
    I: { shape: [[0, 0], [0, -1], [0, -2], [0, 1]], color: '#6cc6d9' },
    S: { shape: [[0, 0], [-1, 0], [0, -1], [1, -1]], color: '#65b32e' },
    Z: { shape: [[0, 0], [1, 0], [0, -1], [-1, -1]], color: '#e51b20' }
  };
  const PIECE_KEYS = Object.keys(TETROMINOS);

  let rainbowActive = false;
  let simAutoMode = true;
  let simRole = 'BOTH'; // 'BOTH' | 'MOVIMENTO' | 'ROTACAO'

  const simPip = document.getElementById('sim-pip');
  const simModeLabel = document.getElementById('sim-mode-label');
  const simRoleBadge = document.getElementById('sim-role-badge');
  const roleSwitcher = document.getElementById('role-switcher');
  const arenaHint = document.getElementById('arena-hint');
  const btnSimAuto = document.getElementById('btn-sim-auto');
  const btnSimPlay = document.getElementById('btn-sim-play');
  const btnSimAttack = document.getElementById('btn-sim-attack');
  const touchButtons = Array.from(document.querySelectorAll('.keycap-btn'));

  function randomPiece() {
    return PIECE_KEYS[Math.floor(Math.random() * PIECE_KEYS.length)];
  }

  function createEmptyGrid() {
    return Array.from({ length: ROWS }, () => Array(COLS).fill(null));
  }

  function rotateOffsets(offsets) {
    // Rotação horária de 90 graus em torno de [0, 0]
    return offsets.map(([x, y]) => [-y, x]);
  }

  class SimBoard {
    constructor(boardCanvasId, nextCanvasId, scoreId, levelId, linesId, feedbackId, isPlayerControlled) {
      this.canvas = document.getElementById(boardCanvasId);
      this.ctx = this.canvas ? this.canvas.getContext('2d') : null;
      this.nextCanvas = document.getElementById(nextCanvasId);
      this.nextCtx = this.nextCanvas ? this.nextCanvas.getContext('2d') : null;
      this.scoreEl = document.getElementById(scoreId);
      this.levelEl = document.getElementById(levelId);
      this.linesEl = document.getElementById(linesId);
      this.feedbackEl = document.getElementById(feedbackId);
      this.isPlayerControlled = isPlayerControlled;
      this.opponent = null;
      this.feedbackTimer = null;
      this.reset();
    }

    reset() {
      this.grid = createEmptyGrid();
      this.queue = [randomPiece(), randomPiece(), randomPiece()];
      this.score = 0;
      this.level = 1;
      this.lines = 0;
      this.dropInterval = 420;
      this.dropTimer = 0;
      this.aiMoveTimer = 0;
      this.targetX = 5;
      this.targetRot = 0;
      this.spawnPiece();
      this.updateHud();
    }

    spawnPiece() {
      const key = this.queue.shift();
      this.queue.push(randomPiece());
      const def = TETROMINOS[key];
      this.active = {
        key,
        color: def.color,
        offsets: def.shape.map((p) => [...p]),
        x: Math.floor(COLS / 2),
        y: 1,
        rotCount: 0
      };

      if (!this.canPlace(this.active.x, this.active.y, this.active.offsets)) {
        // Reinicia suavemente o tabuleiro da demonstração quando atinge o topo
        this.grid = createEmptyGrid();
        this.score = 0;
        this.level = 1;
        this.lines = 0;
        this.dropInterval = 420;
        this.showFeedback('NOVA RODADA', '#82aaff');
      }

      this.planBestMove();
      this.drawNext();
    }

    canPlace(px, py, offsets) {
      for (const [dx, dy] of offsets) {
        const x = px + dx;
        const y = py + dy;
        if (x < 0 || x >= COLS || y >= ROWS) return false;
        if (y >= 0 && this.grid[y][x] !== null) return false;
      }
      return true;
    }

    planBestMove() {
      let bestScore = -Infinity;
      let bestX = this.active.x;
      let bestRot = 0;
      let offsets = this.active.offsets.map((p) => [...p]);
      const maxRots = this.active.key === 'O' ? 1 : 4;

      for (let r = 0; r < maxRots; r++) {
        for (let x = 0; x < COLS; x++) {
          let y = 1;
          if (!this.canPlace(x, y, offsets)) continue;
          while (this.canPlace(x, y + 1, offsets)) y++;

          // Heurística leve: prioriza linhas completas e posição baixa, evita buracos
          const simGrid = this.grid.map((row) => [...row]);
          for (const [dx, dy] of offsets) {
            const gx = x + dx;
            const gy = y + dy;
            if (gy >= 0 && gy < ROWS) simGrid[gy][gx] = this.active.color;
          }

          let cleared = 0;
          let holes = 0;
          let aggHeight = 0;
          for (let row = 0; row < ROWS; row++) {
            if (simGrid[row].every((cell) => cell !== null)) cleared++;
          }
          for (let col = 0; col < COLS; col++) {
            let blockSeen = false;
            for (let row = 0; row < ROWS; row++) {
              if (simGrid[row][col] !== null) {
                if (!blockSeen) {
                  aggHeight += ROWS - row;
                  blockSeen = true;
                }
              } else if (blockSeen) {
                holes++;
              }
            }
          }

          const evalScore = cleared * 120 - holes * 18 - aggHeight * 1.4 + y * 0.6;
          if (evalScore > bestScore) {
            bestScore = evalScore;
            bestX = x;
            bestRot = r;
          }
        }
        offsets = rotateOffsets(offsets);
      }

      this.targetX = bestX;
      this.targetRot = bestRot;
    }

    moveHorizontal(dx) {
      if (!this.active) return false;
      if (this.canPlace(this.active.x + dx, this.active.y, this.active.offsets)) {
        this.active.x += dx;
        return true;
      }
      return false;
    }

    rotate() {
      if (!this.active || this.active.key === 'O') return false;
      const nextOffsets = rotateOffsets(this.active.offsets);
      if (this.canPlace(this.active.x, this.active.y, nextOffsets)) {
        this.active.offsets = nextOffsets;
        this.active.rotCount = (this.active.rotCount + 1) % 4;
        return true;
      }
      return false;
    }

    stepDown() {
      if (!this.active) return;
      if (this.canPlace(this.active.x, this.active.y + 1, this.active.offsets)) {
        this.active.y += 1;
      } else {
        this.lockPiece();
      }
    }

    lockPiece() {
      let toppedOut = false;
      for (const [dx, dy] of this.active.offsets) {
        const gx = this.active.x + dx;
        const gy = this.active.y + dy;
        if (gy <= 0) {
          toppedOut = true;
        }
        if (gy >= 0 && gy < ROWS && gx >= 0 && gx < COLS) {
          this.grid[gy][gx] = this.active.color;
        }
      }

      if (toppedOut) {
        this.grid = createEmptyGrid();
        this.showFeedback('FIM DE JOGO', '#f07178');
        this.score = 0;
        this.level = 1;
        this.lines = 0;
        this.dropInterval = 420;
        this.updateHud();
        this.spawnPiece();
        return;
      }

      this.clearLines();
      this.spawnPiece();
    }

    clearLines() {
      const remaining = [];
      let cleared = 0;
      for (let y = 0; y < ROWS; y++) {
        if (this.grid[y].every((cell) => cell !== null)) {
          cleared++;
        } else {
          remaining.push(this.grid[y]);
        }
      }
      if (cleared === 0) return;

      while (remaining.length < ROWS) {
        remaining.unshift(Array(COLS).fill(null));
      }
      this.grid = remaining;

      this.lines += cleared;
      this.score += (POINTS_MAP[cleared] || 40) * this.level;
      if (this.lines / 3 > this.level) {
        this.level += 1;
        this.dropInterval = Math.max(110, Math.round(this.dropInterval * 0.9));
      }
      this.updateHud();

      const fb = LINE_LABELS[cleared] || { text: `+${cleared} LINHAS!`, color: '#f1e60d' };
      this.showFeedback(fb.text, fb.color);

      if (this.opponent) {
        this.opponent.receiveAttackLine();
      }
    }

    receiveAttackLine() {
      // Remove linha do topo e empurra tudo para cima com 2 buracos aleatórios
      this.grid.shift();
      const holeA = Math.floor(Math.random() * COLS);
      let holeB = Math.floor(Math.random() * COLS);
      if (holeB === holeA) holeB = (holeA + 3) % COLS;
      const attackRow = Array.from({ length: COLS }, (_, x) =>
        x === holeA || x === holeB ? null : ATTACK_COLOR
      );
      this.grid.push(attackRow);

      // Evita sobreposição com a peça ativa
      if (this.active && !this.canPlace(this.active.x, this.active.y, this.active.offsets)) {
        if (this.active.y > 0) this.active.y -= 1;
      }
      this.planBestMove();
    }

    showFeedback(text, color) {
      if (!this.feedbackEl) return;
      this.feedbackEl.textContent = text;
      this.feedbackEl.style.color = color;
      this.feedbackEl.classList.add('is-visible');
      clearTimeout(this.feedbackTimer);
      this.feedbackTimer = setTimeout(() => {
        this.feedbackEl.classList.remove('is-visible');
      }, 900);
    }

    updateHud() {
      if (this.scoreEl) this.scoreEl.textContent = String(this.score);
      if (this.levelEl) this.levelEl.textContent = String(this.level);
      if (this.linesEl) this.linesEl.textContent = String(this.lines);
    }

    update(dt, nowMs) {
      const manual = this.isPlayerControlled && !simAutoMode;

      if (!manual || simRole === 'ROTACAO' || simRole === 'MOVIMENTO') {
        this.aiMoveTimer += dt;
        if (this.aiMoveTimer >= 130) {
          this.aiMoveTimer = 0;
          const aiCanRotate = !manual || simRole === 'MOVIMENTO';
          const aiCanMove = !manual || simRole === 'ROTACAO';

          if (aiCanRotate && this.active.rotCount !== this.targetRot) {
            this.rotate();
          }
          if (aiCanMove) {
            if (this.active.x < this.targetX) this.moveHorizontal(1);
            else if (this.active.x > this.targetX) this.moveHorizontal(-1);
          }
        }
      }

      this.dropTimer += dt;
      if (this.dropTimer >= this.dropInterval) {
        this.dropTimer = 0;
        this.stepDown();
      }

      this.drawBoard(nowMs);
    }

    getBlockColor(baseColor, x, y, nowMs) {
      if (rainbowActive && baseColor !== ATTACK_COLOR) {
        const hue = (nowMs * 0.12 + (x + y) * 25) % 360;
        return `hsl(${hue}, 95%, 58%)`;
      }
      return baseColor;
    }

    drawBoard(nowMs) {
      if (!this.ctx) return;
      const ctx = this.ctx;
      ctx.fillStyle = '#121126';
      ctx.fillRect(0, 0, COLS * CELL, ROWS * CELL);

      // Grade sutil
      ctx.strokeStyle = 'rgba(214, 216, 255, 0.12)';
      ctx.lineWidth = 1;
      for (let c = 1; c < COLS; c++) {
        ctx.beginPath();
        ctx.moveTo(c * CELL + 0.5, 0);
        ctx.lineTo(c * CELL + 0.5, ROWS * CELL);
        ctx.stroke();
      }
      for (let r = 1; r < ROWS; r++) {
        ctx.beginPath();
        ctx.moveTo(0, r * CELL + 0.5);
        ctx.lineTo(COLS * CELL, r * CELL + 0.5);
        ctx.stroke();
      }

      // Blocos fixos
      for (let y = 0; y < ROWS; y++) {
        for (let x = 0; x < COLS; x++) {
          const color = this.grid[y][x];
          if (color) {
            ctx.fillStyle = this.getBlockColor(color, x, y, nowMs);
            ctx.fillRect(x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2);
          }
        }
      }

      // Peça ativa
      if (this.active) {
        for (const [dx, dy] of this.active.offsets) {
          const x = this.active.x + dx;
          const y = this.active.y + dy;
          if (y >= 0 && y < ROWS && x >= 0 && x < COLS) {
            ctx.fillStyle = this.getBlockColor(this.active.color, x, y, nowMs);
            ctx.fillRect(x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2);
          }
        }
      }
    }

    drawNext() {
      if (!this.nextCtx) return;
      const ctx = this.nextCtx;
      ctx.fillStyle = '#121126';
      ctx.fillRect(0, 0, 56, 128);

      const mini = 9;
      this.queue.slice(0, 3).forEach((key, idx) => {
        const def = TETROMINOS[key];
        const cx = 28;
        const cy = 22 + idx * 42;
        ctx.fillStyle = def.color;
        for (const [dx, dy] of def.shape) {
          ctx.fillRect(cx + dx * mini - 4, cy + dy * mini - 4, mini - 1, mini - 1);
        }
      });
    }
  }

  const eq1 = new SimBoard('board-eq1', 'next-eq1', 'score-eq1', 'level-eq1', 'lines-eq1', 'feedback-eq1', true);
  const eq2 = new SimBoard('board-eq2', 'next-eq2', 'score-eq2', 'level-eq2', 'lines-eq2', 'feedback-eq2', false);
  eq1.opponent = eq2;
  eq2.opponent = eq1;

  function syncControlUI() {
    if (btnSimAuto) btnSimAuto.classList.toggle('is-active', simAutoMode);
    if (btnSimPlay) btnSimPlay.classList.toggle('is-active', !simAutoMode);
    if (roleSwitcher) roleSwitcher.hidden = simAutoMode;

    if (simModeLabel) {
      simModeLabel.textContent = simAutoMode ? 'SIMULAÇÃO 2VS2 AO VIVO' : 'CONTROLE MANUAL · EQUIPE 1';
    }
    if (simRoleBadge) {
      if (simAutoMode) simRoleBadge.textContent = 'AUTO DEMO';
      else if (simRole === 'MOVIMENTO') simRoleBadge.textContent = 'MOVIMENTO';
      else if (simRole === 'ROTACAO') simRoleBadge.textContent = 'ROTAÇÃO';
      else simRoleBadge.textContent = 'MOV + ROT';
    }

    const canMove = simAutoMode || simRole === 'BOTH' || simRole === 'MOVIMENTO';
    const canRotate = simAutoMode || simRole === 'BOTH' || simRole === 'ROTACAO';

    touchButtons.forEach((btn) => {
      const act = btn.dataset.act;
      if (act === 'rotate') btn.disabled = !canRotate;
      else btn.disabled = !canMove;
    });
  }

  if (btnSimAuto) {
    btnSimAuto.addEventListener('click', () => {
      simAutoMode = true;
      syncControlUI();
    });
  }

  if (btnSimPlay) {
    btnSimPlay.addEventListener('click', () => {
      simAutoMode = false;
      syncControlUI();
    });
  }

  if (btnSimAttack) {
    btnSimAttack.addEventListener('click', () => {
      eq2.receiveAttackLine();
      eq2.showFeedback('ATAQUE!', '#f07178');
    });
  }

  document.querySelectorAll('[data-sim-role]').forEach((btn) => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('[data-sim-role]').forEach((b) => b.classList.remove('is-active'));
      btn.classList.add('is-active');
      simRole = btn.dataset.simRole;
      syncControlUI();
    });
  });

  function triggerPlayerAction(act) {
    if (simAutoMode) {
      simAutoMode = false;
      syncControlUI();
    }
    const canMove = simRole === 'BOTH' || simRole === 'MOVIMENTO';
    const canRotate = simRole === 'BOTH' || simRole === 'ROTACAO';

    if (act === 'left' && canMove) eq1.moveHorizontal(-1);
    else if (act === 'right' && canMove) eq1.moveHorizontal(1);
    else if (act === 'down' && canMove) eq1.stepDown();
    else if (act === 'rotate' && canRotate) eq1.rotate();
  }

  touchButtons.forEach((btn) => {
    btn.addEventListener('click', () => triggerPlayerAction(btn.dataset.act));
  });

  // Konami Code + Controles de Teclado quando em modo manual
  const KONAMI = [
    'ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown',
    'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight',
    'b', 'a'
  ];
  const keyHistory = [];

  window.addEventListener('keydown', (e) => {
    const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
    keyHistory.push(k);
    if (keyHistory.length > KONAMI.length) keyHistory.shift();

    if (KONAMI.every((val, idx) => keyHistory[idx] === val)) {
      rainbowActive = !rainbowActive;
      if (simPip) simPip.classList.toggle('is-rainbow', rainbowActive);
      if (arenaHint) {
        arenaHint.innerHTML = rainbowActive
          ? '<strong>KONAMI CODE ATIVADO!</strong> Modo Arco-Íris ligado (como em <code>easter_egg.py</code>). Digite novamente para alternar.'
          : 'Dica: digite o <strong>Konami Code</strong> (<code>↑↑↓↓←→←→BA</code>) para testar o Easter Egg do jogo.';
      }
      eq1.showFeedback('KONAMI CODE!', '#82aaff');
      eq2.showFeedback('ARCO-ÍRIS!', '#65b32e');
    }

    if (!simAutoMode) {
      const tag = document.activeElement ? document.activeElement.tagName : '';
      if (tag === 'INPUT' || tag === 'TEXTAREA') return;

      if (e.key === 'a' || e.key === 'A' || e.key === 'ArrowLeft') {
        if (e.key === 'ArrowLeft') e.preventDefault();
        triggerPlayerAction('left');
      } else if (e.key === 'd' || e.key === 'D' || e.key === 'ArrowRight') {
        if (e.key === 'ArrowRight') e.preventDefault();
        triggerPlayerAction('right');
      } else if (e.key === 's' || e.key === 'S' || e.key === 'ArrowDown') {
        if (e.key === 'ArrowDown') e.preventDefault();
        triggerPlayerAction('down');
      } else if (e.key === 'w' || e.key === 'W' || e.key === 'ArrowUp') {
        if (e.key === 'ArrowUp') e.preventDefault();
        triggerPlayerAction('rotate');
      }
    }
  });

  syncControlUI();

  let lastTime = performance.now();
  function loopArena(now) {
    const dt = Math.min(80, now - lastTime);
    lastTime = now;
    eq1.update(dt, now);
    eq2.update(dt, now);
    requestAnimationFrame(loopArena);
  }
  requestAnimationFrame(loopArena);

  /* =========================================================
     4. EXPLORADOR INTERATIVO DAS 5 TELAS DO JOGO
  ========================================================= */
  const STAGES = [
    {
      file: 'src/tela_inicial.py · src/tela_como_jogar.py',
      title: 'Tela Inicial com configuração visual de IP e Tutorial',
      desc: 'Nenhum endereço fica preso no código: o jogador digita o IP do servidor diretamente no campo 3D (padrão 127.0.0.1), escolhe entre 1 VERSUS 1, 2 VERSUS 2 ou abre o manual paginado COMO JOGAR.',
      bullets: [
        'Botões 3D com relevo e feedback visual de conexão em tempo real.',
        'Manual interno dividido em 6 seções com tabelas de controle e dicas.',
        'Detector de Konami Code ativo na tela inicial com sincronização via rede.'
      ],
      preview: `
        <div class="mock-card">
          <h5>TETRA-LINK · MENU</h5>
          <p>Escolha o modo ou informe o servidor</p>
          <div class="mock-row" style="margin-bottom:10px">
            <span class="mock-btn">1 VERSUS 1</span>
            <span class="mock-btn">2 VERSUS 2</span>
            <span class="mock-btn">COMO JOGAR</span>
          </div>
          <div class="mock-input">IP DO SERVIDOR: 127.0.0.1</div>
        </div>
      `
    },
    {
      file: 'src/tela_nomes.py · src/servidor.py',
      title: 'Seleção de nomes de equipes após 4 conexões',
      desc: 'Assim que o 4º cliente entra na sala, o servidor sorteia os papéis e libera a TelaNomes: um representante de cada dupla define o nome da equipe (até 20 caracteres) antes de a partida iniciar.',
      bullets: [
        'No modo 1vs1 local, ambos os jogadores personalizam seus nomes lado a lado.',
        'No modo 2vs2, o servidor sincroniza os confirmados com ESPERA_INICIO (1/2, 2/2).',
        'Suporte a navegação por Tab, Enter para confirmar e Esc para retornar ao início.'
      ],
      preview: `
        <div class="mock-card">
          <h5>INSIRA O NOME DA EQUIPE</h5>
          <p style="color:#38e8ff">Equipe 1 (MOVIMENTO)</p>
          <div class="mock-input" style="margin-bottom:10px">Os Tetramestres</div>
          <div class="mock-row"><span class="mock-btn">INICIAR</span></div>
        </div>
      `
    },
    {
      file: 'src/main.py (desenhar_painel_funcao_countdown)',
      title: 'Contagem regressiva de 10s com animação da função',
      desc: 'Antes da primeira peça cair, todos veem uma contagem de 10 segundos com um painel exclusivo mostrando o nome da sua equipe, a função sorteada (MOVIMENTO ou ROTAÇÃO), teclas e uma peça T animada ilustrando o papel.',
      bullets: [
        'Peça T desliza lateralmente se sua função for MOVIMENTO.',
        'Peça T gira continuamente de 90° em 90° se sua função for ROTAÇÃO.',
        'Garante que os 4 jogadores combinem a estratégia antes do início.'
      ],
      preview: `
        <div class="mock-card">
          <h5 style="font-size:24px">10s</h5>
          <p style="color:#38e8ff">EQUIPE 1 · SUA FUNÇÃO: ROTAÇÃO</p>
          <div class="mock-row"><span class="mock-btn">TECLAS: W ou ↑</span></div>
        </div>
      `
    },
    {
      file: 'src/tela_pausa.py · src/botao_mudo.py · src/gerenciador_musicas.py',
      title: 'Pausa autoritativa em rede e controle global de áudio',
      desc: 'Qualquer jogador pode pausar com Esc ou pelo botão PAUSA no canto inferior direito. Quem pausou decide entre continuar ou voltar ao menu; os demais aguardam com os temporizadores congelados.',
      bullets: [
        'Temporizadores preservam o tempo restante exato durante a pausa.',
        'Trilha sonora (Tetris_theme.mp3) e efeitos (Tetris_clear_line.mp3) gerenciados em tempo real.',
        'Botão SOM/MUDO acessível em todas as telas da aplicação.'
      ],
      preview: `
        <div class="mock-card">
          <h5>JOGO PAUSADO</h5>
          <p>Escolha uma opção para continuar</p>
          <div class="mock-row">
            <span class="mock-btn">CONTINUAR JOGO</span>
            <span class="mock-btn">VOLTAR AO INÍCIO</span>
          </div>
        </div>
      `
    },
    {
      file: 'src/tela_fim_de_jogo.py',
      title: 'Placar comparativo e revanche com novas duplas',
      desc: 'Quando ambos os tabuleiros encerram, o servidor envia RESULTADO_FINAL com a pontuação das equipes. Os 4 jogadores podem votar em REVANCHE para iniciar uma nova partida com papéis re-sorteados.',
      bullets: [
        'Destaque dourado para a equipe vencedora (ou indicação de empate).',
        'Contador ao vivo de confirmações de revanche (ex: 3/4 jogadores).',
        'Botão VOLTAR AO INÍCIO desconecta de forma limpa e retorna ao lobby.'
      ],
      preview: `
        <div class="mock-card">
          <h5>EQUIPE 1 VENCEU!</h5>
          <p>Equipe 1: 2.480 pts · Equipe 2: 1.620 pts</p>
          <div class="mock-row">
            <span class="mock-btn">REVANCHE (4/4)</span>
            <span class="mock-btn">VOLTAR</span>
          </div>
        </div>
      `
    }
  ];

  const stageFileEl = document.getElementById('stage-file');
  const stageTitleEl = document.getElementById('stage-title');
  const stageDescEl = document.getElementById('stage-desc');
  const stageBulletsEl = document.getElementById('stage-bullets');
  const stagePreviewEl = document.getElementById('stage-preview');
  const flowTabs = document.querySelectorAll('.flow-tab');

  function renderStage(idx) {
    const s = STAGES[idx];
    if (!s) return;
    stageFileEl.textContent = s.file;
    stageTitleEl.textContent = s.title;
    stageDescEl.textContent = s.desc;
    stageBulletsEl.innerHTML = s.bullets.map((b) => `<li>${b}</li>`).join('');
    stagePreviewEl.innerHTML = s.preview;
  }

  flowTabs.forEach((tab) => {
    tab.addEventListener('click', () => {
      flowTabs.forEach((t) => {
        t.classList.remove('is-active');
        t.setAttribute('aria-selected', 'false');
      });
      tab.classList.add('is-active');
      tab.setAttribute('aria-selected', 'true');
      renderStage(Number(tab.dataset.stage));
    });
  });
  renderStage(0);

  /* =========================================================
     5. INSPETOR DE PROTOCOLO JSON (SERVIDOR <-> CLIENTES)
  ========================================================= */
  const PROTOCOLS = {
    INICIAR_JOGO: {
      dir: 'Servidor → 4 Clientes (TCP :5555)',
      desc: 'Sorteia os papéis dentro das duplas, envia os nomes confirmados e sincroniza a fila inicial de peças.',
      code: `{
  "tipo": "INICIAR_JOGO",
  "papel": "EQUIPE_1_MOVIMENTO",
  "id": 0,
  "pecas_eq1": ["T", "I", "O", "L", "S"],
  "pecas_eq2": ["J", "Z", "T", "I", "O"],
  "nome_eq1": "Equipe 1",
  "nome_eq2": "Equipe 2"
}`
    },
    ACAO: {
      dir: 'Cliente → Servidor → Demais Clientes',
      desc: 'Propaga comandos de movimento/rotação em tempo real e correções de descida da autoridade.',
      code: `{
  "tipo": "ACAO",
  "equipe": "EQUIPE_1",
  "tecla": "DESCER",
  "blocos": [[5, 8], [4, 8], [6, 8], [5, 7]]
}`
    },
    GRID_SYNC: {
      dir: 'Autoridade da Equipe → Servidor → Demais Clientes',
      desc: 'Ao fixar uma peça, a autoridade envia o estado completo da matriz 10×20 e o servidor gera NOVA_PECA.',
      code: `{
  "tipo": "GRID_SYNC",
  "equipe": "EQUIPE_1",
  "id_peca": 14,
  "grid": [[null, ...], ...],
  "forma": "I",
  "linhas": 6,
  "pontos": 480,
  "level": 3
}`
    },
    LINHA_ATAQUE: {
      dir: 'Autoridade Alvo → Servidor → Clientes',
      desc: 'Ao receber SOLICITAR_ATAQUE, a autoridade sorteia os buracos e replica a linha de lixo para todos.',
      code: `{
  "tipo": "LINHA_ATAQUE",
  "equipe": "EQUIPE_2",
  "buracos": [2, 7]
}`
    },
    RESULTADO_FINAL: {
      dir: 'Servidor → 4 Clientes',
      desc: 'Quando ambas as equipes reportam FIM_JOGO_REPORT, o placar final é consolidado e habilita a revanche.',
      code: `{
  "tipo": "RESULTADO_FINAL",
  "pontos_eq1": 2480,
  "pontos_eq2": 1620,
  "nome_eq1": "Os Tetramestres",
  "nome_eq2": "Stack Overflow"
}`
    }
  };

  const protoDirEl = document.getElementById('proto-dir');
  const protoDescEl = document.getElementById('proto-desc');
  const protoCodeEl = document.getElementById('proto-code');
  const protoTabs = document.querySelectorAll('.proto-tab');

  function renderProto(key) {
    const p = PROTOCOLS[key];
    if (!p) return;
    protoDirEl.textContent = p.dir;
    protoDescEl.textContent = p.desc;
    protoCodeEl.textContent = p.code;
  }

  protoTabs.forEach((tab) => {
    tab.addEventListener('click', () => {
      protoTabs.forEach((t) => t.classList.remove('is-active'));
      tab.classList.add('is-active');
      renderProto(tab.dataset.proto);
    });
  });
  renderProto('INICIAR_JOGO');
})();
