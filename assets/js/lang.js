// Legal pages hold both languages. When the Malay section is the one in view (#ms),
// the header link offers English instead.
(function () {
  var link = document.querySelector('[data-lang-jump]');
  if (!link) return;

  function render() {
    var code = location.hash === '#ms' ? 'en' : 'ms';
    link.textContent = code === 'en' ? 'English' : 'Bahasa Malaysia';
    link.setAttribute('href', '#' + code);
    link.setAttribute('lang', code);
  }

  window.addEventListener('hashchange', render);
  render();
})();
