/**
 * AWS SAA-C03 & Cloud Architecture CBT Simulator
 * - Zero duplicate questions (sub_topic round-robin sampling)
 * - Official SAA-C03 weights: D1 30%, D2 26%, D3 24%, D4 20% | Pass 72%
 */
class SaaCBTSimulator {
  constructor() {
    this.questions = [];
    this.currentIndex = 0;
    this.userAnswers = {};
    this.flagged = new Set();
    this.checked = new Set();
    this.mode = 'study';
    this.timerInterval = null;
    this.secondsLeft = 0;
    this.passingPct = 75;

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

  sampleBySubtopic(pool, count) {
    const buckets = new Map();
    this.shuffle(pool).forEach(q => {
      const k = q.sub_topic || q.id;
      if (!buckets.has(k)) buckets.set(k, []);
      buckets.get(k).push(q);
    });
    const keys = this.shuffle(Array.from(buckets.keys()));
    const picked = [];
    let round = 0;
    while (picked.length < count) {
      let added = false;
      for (const k of keys) {
        const list = buckets.get(k);
        if (round < list.length) {
          picked.push(list[round]);
          added = true;
          if (picked.length >= count) break;
        }
      }
      if (!added) break;
      round++;
    }
    return picked;
  }

  startExam() {
    const setVal = document.querySelector('input[name="examSet"]:checked').value;
    const countVal = parseInt(document.querySelector('input[name="examCount"]:checked').value, 10);
    this.mode = document.querySelector('input[name="examMode"]:checked').value;

    const data = window.EXAM_DATA || {};
    let selected = [];
    if (setVal === 'mock_random') {
      const weights = { domain1: 0.25, domain2: 0.25, domain3: 0.25, domain4: 0.25 };
      let remaining = countVal;
      const keys = Object.keys(weights);
      keys.forEach((dk, idx) => {
        const take = idx === keys.length - 1 ? remaining : Math.round(countVal * weights[dk]);
        remaining -= take;
        selected.push(...this.sampleBySubtopic(data[dk] || [], Math.max(0, take)));
      });
      selected = this.shuffle(selected);
    } else {
      const pool = data[setVal] || [];
      selected = this.sampleBySubtopic(pool, Math.min(countVal, pool.length));
    }

    this.questions = selected;
    this.currentIndex = 0;
    this.userAnswers = {};
    this.flagged.clear();
    this.checked.clear();
    this.secondsLeft = this.questions.length * 144; // 2 min per question (65Q = 130 min)

    this.updateModeUI();
    this.showView('exam');
    this.startTimer();
    this.renderQuestion();
    this.renderNavGrid();
  }

  updateModeUI() {
    this.modeIcon.textContent = this.mode === 'study' ? '💡' : '⏱️';
    this.modeLabel.textContent = this.mode === 'study' ? '학습 모드' : '실전 모드';
  }

  showView(name) {
    this.startScreen.classList.toggle('active', name === 'start');
    this.examScreen.classList.toggle('active', name === 'exam');
    this.resultScreen.classList.toggle('active', name === 'result');
    this.timerBox.classList.toggle('hidden', name !== 'exam');
  }

  showStart() {
    clearInterval(this.timerInterval);
    this.showView('start');
  }

  startTimer() {
    clearInterval(this.timerInterval);
    const render = () => {
      const m = Math.floor(this.secondsLeft / 60);
      const s = this.secondsLeft % 60;
      this.timeDisplay.textContent = `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
    };
    render();
    this.timerInterval = setInterval(() => {
      if (this.secondsLeft > 0) {
        this.secondsLeft--;
        render();
      } else {
        clearInterval(this.timerInterval);
        this.finishExam();
      }
    }, 1000);
  }

  renderQuestion() {
    const q = this.questions[this.currentIndex];
    if (!q) return;

    this.qIndexBadge.textContent = `Q${this.currentIndex + 1} / ${this.questions.length}`;
    this.qDomainBadge.textContent = q.domain;
    this.qSubtopicBadge.textContent = q.sub_topic;
    this.qTextKr.textContent = q.question_kr;

    const chosen = this.userAnswers[q.id];
    const showFeedback = this.mode === 'study' && (this.checked.has(q.id) || chosen !== undefined);

    this.optionsList.innerHTML = '';
    q.options.forEach((opt, idx) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'option-btn';
      btn.textContent = opt;
      if (chosen === idx) btn.classList.add('selected');
      if (showFeedback) {
        if (idx === q.answer_index) btn.classList.add('correct');
        else if (chosen === idx) btn.classList.add('wrong');
      }
      btn.addEventListener('click', () => {
        this.userAnswers[q.id] = idx;
        if (this.mode === 'study') this.checked.add(q.id);
        this.renderQuestion();
        this.renderNavGrid();
      });
      this.optionsList.appendChild(btn);
    });

    if (showFeedback) {
      const ok = chosen === q.answer_index;
      this.feedbackBox.classList.remove('hidden', 'correct', 'wrong');
      this.feedbackBox.classList.add(ok ? 'correct' : 'wrong');
      this.feedbackHeader.textContent = ok
        ? `✅ 정답입니다! (${q.answer_letter})`
        : `❌ 오답입니다. 정답은 ${q.answer_letter} 입니다.`;
      this.feedbackConcept.textContent = `핵심 아키텍처 개념: ${q.key_concept}`;
      this.feedbackText.textContent = q.explanation;
    } else {
      this.feedbackBox.classList.add('hidden');
    }

    document.getElementById('prev-btn').disabled = this.currentIndex === 0;
    document.getElementById('next-btn').disabled = this.currentIndex === this.questions.length - 1;
    document.getElementById('check-ans-btn').style.display = this.mode === 'study' ? 'inline-flex' : 'none';
  }

  checkCurrent() {
    const q = this.questions[this.currentIndex];
    if (!q) return;
    this.checked.add(q.id);
    this.renderQuestion();
  }

  goTo(idx) {
    if (idx < 0 || idx >= this.questions.length) return;
    this.currentIndex = idx;
    this.renderQuestion();
    this.renderNavGrid();
  }

  renderNavGrid() {
    this.navGrid.innerHTML = '';
    this.questions.forEach((q, idx) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'nav-item';
      b.textContent = idx + 1;
      if (idx === this.currentIndex) b.classList.add('current');
      if (this.userAnswers[q.id] !== undefined) b.classList.add('answered');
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
      if (!byDomain[q.domain]) byDomain[q.domain] = { total: 0, ok: 0 };
      byDomain[q.domain].total++;
      if (this.userAnswers[q.id] === q.answer_index) {
        correct++;
        byDomain[q.domain].ok++;
      }
    });

    const pct = this.questions.length ? Math.round((correct / this.questions.length) * 100) : 0;
    const passed = pct >= this.passingPct;
    const scaled = Math.round(100 + pct * 9);
    const passScaled = Math.round(100 + this.passingPct * 9);
    const examTitle = (document.querySelector('.exam-title')?.textContent || 'CBT').replace(/\s*CBT$/i, '');

    const banner = document.getElementById('result-status-banner');
    banner.className = `result-banner ${passed ? 'pass' : 'fail'}`;
    banner.textContent = passed
      ? `🎉 합격 기준 통과! (환산 ${scaled} / 1,000점)`
      : `📘 보완 학습 권장 (환산 ${scaled} / 1,000점 · 합격 기준 ${passScaled}점)`;

    document.getElementById('result-score-pct').textContent = `${pct}%`;
    document.getElementById('result-score-detail').textContent =
      `${correct} / ${this.questions.length} 정답 (${examTitle} 합격 기준 ${this.passingPct}% · ${passScaled}/1,000점)`;

    const bd = document.getElementById('domain-breakdown');
    bd.innerHTML = '<h3>영역별 성취도 분석</h3>' + Object.entries(byDomain).map(([d, st]) => {
      const dp = Math.round((st.ok / st.total) * 100);
      return `<div class="bd-row"><span>${d}</span><strong>${st.ok} / ${st.total} (${dp}%)</strong></div>`;
    }).join('');

    const wrongCount = this.questions.length - correct;
    const reviewBtn = document.getElementById('review-wrong-btn');
    reviewBtn.style.display = wrongCount > 0 ? 'inline-flex' : 'none';
    reviewBtn.textContent = `🔍 오답 ${wrongCount}문항 다시 풀기`;

    this.showView('result');
  }

  startWrongReview() {
    const wrong = this.questions.filter(q => this.userAnswers[q.id] !== q.answer_index);
    if (!wrong.length) return;
    this.questions = wrong;
    this.currentIndex = 0;
    this.userAnswers = {};
    this.checked.clear();
    this.flagged.clear();
    this.mode = 'study';
    this.updateModeUI();
    this.showView('exam');
    this.renderQuestion();
    this.renderNavGrid();
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.saaCbt = new SaaCBTSimulator();
});
