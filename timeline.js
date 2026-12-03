(function () {
  'use strict';
  var framed = window.self !== window.top;

  function pageScrolls() {
    return document.documentElement.scrollHeight > window.innerHeight + 5;
  }
  function post(msg) {
    try { window.parent.postMessage(msg, '*'); } catch (e) {}
  }

  function init(root) {
    var list = root.querySelector('.usni-ts-list');
    var nav = root.querySelector('.usni-ts-navin');
    var links = nav ? Array.prototype.slice.call(nav.querySelectorAll('a')) : [];
    var embed = document.body.classList.contains('usni-ts-embed');

    // Month buttons: scroll inside this page, or ask the parent page to scroll when the iframe is full height.
    links.forEach(function (a) {
      a.addEventListener('click', function (ev) {
        var target = document.getElementById(a.getAttribute('data-k'));
        if (!target) return;
        ev.preventDefault();
        if (pageScrolls() || !framed) {
          target.scrollIntoView({ behavior: 'smooth', block: 'start' });
        } else {
          post({ type: 'usni-ts-scrollto', top: target.getBoundingClientRect().top + window.pageYOffset });
        }
      });
    });

    // Tell the parent page how tall the timeline is, so the iframe can fit it.
    if (embed && framed) {
      var sendHeight = function () { post({ type: 'usni-ts-height', height: Math.ceil(document.documentElement.scrollHeight) }); };
      if ('ResizeObserver' in window) new ResizeObserver(sendHeight).observe(document.body);
      window.addEventListener('load', sendHeight);
      sendHeight();
    }

    if (!('IntersectionObserver' in window)) return;
    root.classList.add('is-js');

    // Ribbon fill: follows scrolling where this page scrolls, otherwise follows the stories as they come into view.
    var itemFill = 0, ticking = false;
    function progress() {
      var p;
      if (pageScrolls()) {
        var r = list.getBoundingClientRect();
        p = (window.innerHeight * 0.6 - r.top) / r.height;
      } else {
        p = itemFill;
      }
      list.style.setProperty('--p', Math.min(1, Math.max(0, p)).toFixed(4));
      ticking = false;
    }
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(progress); }
    }, { passive: true });
    window.addEventListener('resize', progress);

    // Pop each story in as it scrolls into view.
    var popObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add('is-in');
        popObserver.unobserve(e.target);
        itemFill = Math.max(itemFill, (e.target.offsetTop + 40) / list.offsetHeight);
        progress();
      });
    }, { rootMargin: '0px 0px -18% 0px', threshold: 0.2 });
    root.querySelectorAll('.usni-ts-item').forEach(function (el) { popObserver.observe(el); });

    // Highlight the month in view in the month bar.
    var monthObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        links.forEach(function (a) {
          var on = a.getAttribute('data-k') === e.target.id;
          a.classList.toggle('is-on', on);
          if (on && nav) nav.scrollLeft = a.offsetLeft - nav.clientWidth / 2 + a.clientWidth / 2;
        });
      });
    }, { rootMargin: '-35% 0px -60% 0px' });
    root.querySelectorAll('.usni-ts-month').forEach(function (el) { monthObserver.observe(el); });

    progress();
  }
  function start() { document.querySelectorAll('.usni-ts').forEach(init); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
