(() => {
  const root = document.documentElement;
  const preference = matchMedia('(prefers-color-scheme: dark)');
  const STYLES = ['circuit', 'gate', 'metro', 'classic'];
  const read = key => { try { return localStorage.getItem(key); } catch { return null; } };
  const write = (key, value) => {
    try { value == null ? localStorage.removeItem(key) : localStorage.setItem(key, value); } catch {}
  };
  const themeChoice = () => {
    const saved = read('campus-theme');
    return saved === 'light' || saved === 'dark' ? saved : 'system';
  };
  const applyTheme = () => {
    const choice = themeChoice();
    root.dataset.theme = choice === 'system' ? (preference.matches ? 'dark' : 'light') : choice;
  };
  const savedStyle = read('campus-style');
  root.dataset.style = STYLES.includes(savedStyle) ? savedStyle : 'circuit';
  root.toggleAttribute('data-winter', read('campus-winter') === 'on');
  applyTheme();

  document.addEventListener('DOMContentLoaded', () => {
    const dialog = document.getElementById('settingsDialog');
    const winterToggle = document.getElementById('winterToggle');
    winterToggle.checked = root.hasAttribute('data-winter');
    const loadWinter = () => import('/assets/winter.js').then(module => module.updateWinter());
    if (winterToggle.checked) loadWinter();
    winterToggle.addEventListener('change', () => {
      root.toggleAttribute('data-winter', winterToggle.checked);
      write('campus-winter', winterToggle.checked ? 'on' : 'off');
      loadWinter();
    });
    for (const input of document.querySelectorAll('input[name="appTheme"]')) {
      input.checked = input.value === themeChoice();
      input.addEventListener('change', () => {
        write('campus-theme', input.value === 'system' ? null : input.value);
        applyTheme();
      });
    }
    for (const input of document.querySelectorAll('input[name="appStyle"]')) {
      input.checked = input.value === root.dataset.style;
      input.addEventListener('change', () => {
        root.dataset.style = input.value;
        write('campus-style', input.value);
      });
    }
    for (const button of document.querySelectorAll('[data-open-settings]')) {
      button.addEventListener('click', () => dialog.showModal());
    }
    // Клик по затемнённому фону закрывает окно настроек.
    dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  });
  preference.addEventListener('change', () => { if (themeChoice() === 'system') applyTheme(); });
})();
