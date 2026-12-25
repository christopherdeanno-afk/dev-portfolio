(async () => {
  const RUNS = 10;
  const sleep = (ms) => new Promise(r => setTimeout(r, ms));
  const getTurns = () => [...document.querySelectorAll('[data-message-author-role]')];

  const findScroller = () => {
    const first = getTurns()[0];
    let scroller = document.scrollingElement || document.documentElement;
    let p = first;
    while (p) {
      if (p.scrollHeight > p.clientHeight + 50) { scroller = p; break; }
      p = p.parentElement;
    }
    return scroller;
  };

  if (!getTurns().length) {
    alert('No messages detected. Open the chat first.');
    return;
  }

  let bestTurns = [];
  let bestText = '';
  const counts = [];

  for (let run = 1; run <= RUNS; run++) {
    const scroller = findScroller();

    // Aggressive load-to-top pass
    let lastCount = 0, stable = 0;
    for (let i = 0; i < 180 && stable < 10; i++) {
      scroller.scrollTop = 0;
      window.scrollTo(0, 0);
      await sleep(450);

      const c = getTurns().length;
      if (c === lastCount) stable++;
      else { lastCount = c; stable = 0; }
    }

    // Capture current pass
    const turns = getTurns();
    counts.push(turns.length);

    const text = turns.map(t => {
      const role = (t.getAttribute('data-message-author-role') || 'MESSAGE').toUpperCase();
      const msg = (t.textContent || '').trim();
      return `[${role}]\n${msg}\n\n==================================================`;
    }).join('\n\n');

    if (turns.length > bestTurns.length || text.length > bestText.length) {
      bestTurns = turns;
      bestText = text;
    }

    console.log(`Pass ${run}/${RUNS}: turns=${turns.length}, chars=${text.length}`);
    await sleep(700);
  }

  // Copy + download best capture
  await navigator.clipboard.writeText(bestText).catch(() => {});
  const blob = new Blob([bestText], { type: 'text/plain;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = `open_chat_export_best_of_${RUNS}_${Date.now()}.txt`;
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { a.remove(); URL.revokeObjectURL(url); }, 2000);

  alert(
    `Done.\nRuns: ${RUNS}\nPer-run turn counts: ${counts.join(', ')}\nBest turns: ${bestTurns.length}\nCopied to clipboard + attempted download.`
  );
})();
