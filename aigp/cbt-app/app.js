/**
 * AI Governance & IAPP AIGP CBT Simulator
 * - Zero duplicate questions (sub_topic round-robin sampling)
 * - 100% static compatible (0ms load from window.EXAM_DATA)
 */

class AigpCBTSimulator {
  constructor() {
    this.questions = [];
    this.currentIndex = 0;
    this.userAnswers = {};
    this.flagged = new Set();
    this.checked = new Set();
    this.mode = 'study';
    this.koreanVisible = true;
    this.timerInterval = null;
    this.secondsLeft = 0;
    this.passingPct = 70;

    this.bindDOM();
    this.bindEvents();
  }

  bindDOM() {
    this.startScreen = document.getElementById('start-screen');
    this.examScreen = document.getElementById('exam-screen');
    this.resultScreen = document.getElementById('result-screen');
    this.timerBox = document.getElementById('timer-box');
    this.timeDisplay = document.getElementById('time-display');
    this.modeToggleBtn = document.getElementById('mode-toggle-btn');
    this.modeIcon = document.getElementById('mode-icon');
    this.modeLabel = document.getElementById('mode-label');

    this.qIndexBadge = document.getElementById('q-index-badge');
    this.qDomainBadge = document.getElementById('q-domain-badge');
    this.qSubtopicBadge = document.getElementById('q-subtopic-badge');
    this.qTextEn = document.getElementById('q-text-en');
    this.qTextKr = document.getElementById('q-text-kr');
    this.optionsList = document.getElementById('options-list');
    this.feedbackBox = document.getElementById('feedback-box');
    this.feedbackHeader = document.getElementById('feedback-header');
    this.feedbackConcept = document.getElementById('feedback-concept');
    this.feedbackText = document.getElementById('feedback-text');
    this.navGrid = document.getElementById('nav-grid');
  }

  bindEvents() {
    document.getElementById('start-btn').addEventListener('click', () => this.startExam());
    document.getElementById('prev-btn').addEventListener('click', () => this.goTo(this.currentIndex - 1));
    document.getElementById('next-btn').addEventListener('click', () => this.goTo(this.currentIndex + 1));
    document.getElementById('check-ans-btn').addEventListener('click', () => this.checkCurrent());
    document.getElementById('finish-btn').addEventListener('click', () => this.finishExam());
    document.getElementById('toggle-kr-btn').addEventListener('click', () => {
      this.koreanVisible = !this.koreanVisible;
      this.renderQuestion();
    });
    document.getElementById('toggle-flag-btn').addEventListener('click', () => {
      const q = this.questions[this.currentIndex];
      if (!q) return;
      if (this.flagged.has(q.id)) this.flagged.delete(q.id); else this.flagged.add(q.id);
      this.renderNavGrid();
    });
    document.getElementById('review-wrong-btn').addEventListener('click', () => this.startWrongReview());
    document.getElementById('restart-btn').addEventListener('click', () => this.showStart());
    this.modeToggleBtn.addEventListener('click', () => {
      this.mode = this.mode === 'study' ? 'exam' : 'study';
      this.updateModeUI();
      this.renderQuestion();
    });
  }

  shuffle(arr) {
    const a = [...arr];
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  shuffleOptions(q) {
    const correctEn = (q.options.find(o => o.key === q.correct_answer) || {}).text_en || '';
    const keys = ['A', 'B', 'C', 'D'];
    let newCorrect = q.correct_answer;
    const opts = this.shuffle(q.options).map((o, idx) => {
      const key = keys[idx];
      if (o.text_en === correctEn) newCorrect = key;
      return { key, text_en: o.text_en, text_kr: o.text_kr };
    });
    return {
      ...q,
      options: opts,
      correct_answer: newCorrect,
      explanation_kr: (q.explanation_kr || '').replace(/^정답은 [A-D]입니다\./, `정답은 ${newCorrect}입니다.`)
    };
  }

  sampleDiverse(pool, count) {
    const topicMap = {};
    pool.forEach(q => {
      const t = q.sub_topic || q.key_concept || 'general';
      if (!topicMap[t]) topicMap[t] = [];
      topicMap[t].push(q);
    });
    Object.keys(topicMap).forEach(k => { topicMap[k] = this.shuffle(topicMap[k]); });
    const topics = this.shuffle(Object.keys(topicMap));
    const selected = [];
    const seen = new Set();
    let round = 0;
    while (selected.length < count) {
      let added = 0;
      for (const t of topics) {
        if (selected.length >= count) break;
        if (topicMap[t].length > round) {
          const q = topicMap[t][round];
          if (!seen.has(q.id)) {
            selected.push(q);
            seen.add(q.id);
            added++;
          }
        }
      }
      round++;
      if (added === 0) break;
    }
    return this.shuffle(selected);
  }

  startExam() {
    if (!window.EXAM_DATA) return alert('문제 데이터를 불러오지 못했습니다.');
    const setVal = document.querySelector('input[name="examSet"]:checked').value;
    const count = parseInt(document.querySelector('input[name="examCount"]:checked').value, 10) || 20;
    this.mode = document.querySelector('input[name="examMode"]:checked').value;
    this.koreanVisible = (this.mode === 'study');

    let pool = [];
    if (setVal === 'mock_random') {
      const weights = { domain1: 0.22, domain2: 0.28, domain3: 0.25, domain4: 0.25 };
      let remaining = count;
      const keys = Object.keys(weights);
      keys.forEach((k, idx) => {
        const c = (idx === keys.length - 1) ? remaining : Math.round(count * weights[k]);
        remaining -= c;
        pool = pool.concat(this.sampleDiverse(window.EXAM_DATA[k] || [], c));
      });
      pool = this.shuffle(pool);
    } else {
      pool = this.sampleDiverse(window.EXAM_DATA[setVal] || [], Math.min(count, (window.EXAM_DATA[setVal] || []).length));
    }

    this.questions = pool.map(q => this.shuffleOptions(q));
    this.currentIndex = 0;
    this.userAnswers = {};
    this.flagged = new Set();
    this.checked = new Set();

    clearInterval(this.timerInterval);
    this.secondsLeft = Math.round(this.questions.length * 1.8 * 60);
    if (this.mode === 'exam') {
      this.timerBox.classList.remove('hidden');
      this.updateTimer();
      this.timerInterval = setInterval(() => {
        this.secondsLeft--;
        this.updateTimer();
        if (this.secondsLeft <= 0) this.finishExam();
      }, 1000);
    } else {
      this.timerBox.classList.add('hidden');
    }

    this.startScreen.classList.remove('active');
    this.resultScreen.classList.remove('active');
    this.examScreen.classList.add('active');
    this.updateModeUI();
    this.renderNavGrid();
    this.renderQuestion();
  }

  updateTimer() {
    const m = String(Math.floor(this.secondsLeft / 60)).padStart(2, '0');
    const s = String(this.secondsLeft % 60).padStart(2, '0');
    this.timeDisplay.textContent = `${m}:${s}`;
  }

  updateModeUI() {
    this.modeIcon.textContent = this.mode === 'study' ? '💡' : '⏱️';
    this.modeLabel.textContent = this.mode === 'study' ? '학습 모드' : '실전 모드';
  }

  goTo(idx) {
    if (idx < 0 || idx >= this.questions.length) return;
    this.currentIndex = idx;
    this.renderQuestion();
    this.renderNavGrid();
  }

  renderQuestion() {
    const q = this.questions[this.currentIndex];
    if (!q) return;
    this.qIndexBadge.textContent = `Question ${this.currentIndex + 1} / ${this.questions.length}`;
    this.qDomainBadge.textContent = q.domain_name;
    this.qSubtopicBadge.textContent = `📌 ${q.key_concept}`;
    this.qTextEn.textContent = q.question_en;
    this.qTextKr.textContent = q.question_kr;
    this.qTextKr.style.display = this.koreanVisible ? 'block' : 'none';

    const selected = this.userAnswers[q.id];
    const showFeedback = this.mode === 'study' && (this.checked.has(q.id) || !!selected);

    this.optionsList.innerHTML = '';
    q.options.forEach(opt => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'option-btn';
      if (selected === opt.key) btn.classList.add('selected');
      if (showFeedback) {
        if (opt.key === q.correct_answer) btn.classList.add('correct');
        else if (selected === opt.key) btn.classList.add('wrong');
      }
      btn.innerHTML = `<span class="opt-key">${opt.key}</span><div class="opt-texts"><div class="opt-en">${opt.text_en}</div>${this.koreanVisible ? `<div class="opt-kr">${opt.text_kr}</div>` : ''}</div>`;
      btn.addEventListener('click', () => {
        this.userAnswers[q.id] = opt.key;
        if (this.mode === 'study') this.checked.add(q.id);
        this.renderQuestion();
        this.renderNavGrid();
      });
      this.optionsList.appendChild(btn);
    });

    if (showFeedback) {
      const isCorrect = selected === q.correct_answer;
      this.feedbackBox.classList.remove('hidden');
      this.feedbackHeader.textContent = isCorrect ? '✅ 정답입니다!' : `❌ 오답입니다 (정답: ${q.correct_answer})`;
      this.feedbackConcept.textContent = `핵심 개념: ${q.key_concept}`;
      this.feedbackText.textContent = q.explanation_kr;
    } else {
      this.feedbackBox.classList.add('hidden');
    }
  }

  checkCurrent() {
    const q = this.questions[this.currentIndex];
    if (!q) return;
    this.checked.add(q.id);
    this.mode = 'study';
    this.updateModeUI();
    this.renderQuestion();
  }

  renderNavGrid() {
    this.navGrid.innerHTML = '';
    this.questions.forEach((q, idx) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'nav-btn';
      b.textContent = idx + 1;
      if (idx === this.currentIndex) b.classList.add('current');
      if (this.userAnswers[q.id]) b.classList.add('answered');
      if (this.flagged.has(q.id)) b.classList.add('flagged');
      b.addEventListener('click', () => this.goTo(idx));
      this.navGrid.appendChild(b);
    });
  }

  finishExam() {
    clearInterval(this.timerInterval);
    let correct = 0;
    const byDomain = {};
    this.questions.forEach(q => {
      if (!byDomain[q.domain]) byDomain[q.domain] = { name: q.domain_name, total: 0, ok: 0 };
      byDomain[q.domain].total++;
      if (this.userAnswers[q.id] === q.correct_answer) {
        correct++;
        byDomain[q.domain].ok++;
      }
    });
    const pct = Math.round((correct / this.questions.length) * 100);
    const passed = pct >= this.passingPct;
    document.getElementById('result-status-title').textContent = passed ? '🎉 합격 기준 통과 (PASS)!' : '📚 조금 더 보완이 필요합니다 (FAIL)';
    document.getElementById('result-score-summary').textContent = `정답률 ${pct}% (${correct} / ${this.questions.length}문항) · 기준 ${this.passingPct}%`;

    const bd = document.getElementById('domain-breakdown');
    bd.innerHTML = Object.values(byDomain).map(d => {
      const dp = Math.round((d.ok / d.total) * 100);
      return `<div style="padding:0.75rem;border:1px solid #e2e8f0;border-radius:8px;margin-bottom:0.6rem;display:flex;justify-content:space-between;"><strong>${d.name}</strong><span>${d.ok}/${d.total} (${dp}%)</span></div>`;
    }).join('');

    this.examScreen.classList.remove('active');
    this.resultScreen.classList.add('active');
  }

  startWrongReview() {
    const wrongs = this.questions.filter(q => this.userAnswers[q.id] !== q.correct_answer);
    if (!wrongs.length) return alert('축하합니다! 오답이 하나도 없습니다.');
    this.questions = wrongs;
    this.currentIndex = 0;
    this.mode = 'study';
    this.koreanVisible = true;
    this.resultScreen.classList.remove('active');
    this.examScreen.classList.add('active');
    this.updateModeUI();
    this.renderNavGrid();
    this.renderQuestion();
  }

  showStart() {
    clearInterval(this.timerInterval);
    this.examScreen.classList.remove('active');
    this.resultScreen.classList.remove('active');
    this.startScreen.classList.add('active');
    this.timerBox.classList.add('hidden');
  }
}

document.addEventListener('DOMContentLoaded', () => { window.cbtApp = new AigpCBTSimulator(); });
