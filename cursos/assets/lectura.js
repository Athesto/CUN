(() => {
  const url = new URL(location.href);
  const flat = url.searchParams.get('vista') === 'lectura';

  for (const view of document.querySelectorAll('.view.overview, .view.session')) {
    const nav = document.createElement('nav');
    nav.className = 'view-switch';
    nav.setAttribute('aria-label', 'Formato de lectura');

    for (const [label, isFlat] of [['Cornell', false], ['Lectura plana (TTS)', true]]) {
      const destination = new URL(url);
      if (isFlat) destination.searchParams.set('vista', 'lectura');
      else destination.searchParams.delete('vista');
      destination.hash = view.id;

      const link = document.createElement('a');
      link.href = destination.href;
      link.textContent = label;
      if (flat === isFlat) link.setAttribute('aria-current', 'page');
      link.addEventListener('click', () => {
        const target = document.getElementById(location.hash.slice(1));
        if (target?.closest('[data-view]') === view) link.hash = location.hash;
      });
      nav.append(link);
    }
    view.querySelector('.page-head').append(nav);
  }

  if (!flat) return;

  document.title = document.title.replace('Cuaderno de clase', 'Lectura plana');

  function preserveBlock(source, destination) {
    if (source.id) destination.id = source.id;
    if (source.dataset.block) destination.dataset.block = source.dataset.block;
  }

  for (const table of document.querySelectorAll('.view table.cornell, .view table.data-table')) {
    const cornell = table.classList.contains('cornell');
    const labels = Array.from(table.tHead.rows[0].cells, cell => cell.textContent.trim());
    const container = document.createElement('div');
    container.className = 'flat-table';
    preserveBlock(table, container);

    for (const body of table.tBodies) {
      for (const row of body.rows) {
        const section = document.createElement('section');
        section.className = 'flat-row';
        preserveBlock(row, section);

        Array.from(row.cells).forEach((cell, index) => {
          const paragraph = document.createElement('div');
          if (cornell) {
            paragraph.className = index === 0 ? 'flat-question' : 'flat-answer';
          } else {
            paragraph.className = 'flat-field';
            const label = document.createElement('strong');
            label.textContent = labels[index] + ': ';
            paragraph.append(label);
          }
          paragraph.append(...cell.childNodes);
          section.append(paragraph);
        });
        container.append(section);
      }
    }
    table.closest('.table-wrap').replaceWith(container);
  }

  // Keep timestamps clickable while excluding their numbers from spoken text.
  for (const link of document.querySelectorAll('a.timestamp')) {
    const time = link.textContent.trim();
    if (!time) continue;
    const span = document.createElement('span');
    span.dataset.time = time;
    span.setAttribute('aria-hidden', 'true');
    link.setAttribute('aria-hidden', 'true');
    link.replaceChildren(span);
  }
})();
