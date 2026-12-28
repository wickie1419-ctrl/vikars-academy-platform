// Sends key visitor actions to Google Analytics 4 (page views are sent by the Google tag in each page's <head>).
// Never add names, phone numbers, message text or full WhatsApp links to an event: Google does not allow personal data.
(function () {
  var live = /^(www\.)?vikarsacademy\.in$/.test(location.hostname);

  function track(name, params) {
    // Preview and local copies only log, so test bookings are not counted as real ones.
    if (!live) { console.info('[analytics test]', name, params || {}); return; }
    if (typeof window.gtag === 'function') window.gtag('event', name, params || {});
  }

  // Where on the page the visitor tapped.
  function place(el) {
    if (el.id === 'walink') return 'demo_form_done';
    if (el.closest('.wa')) return 'floating_button';
    if (el.closest('.mbar')) return 'mobile_bar';
    if (el.closest('header')) return 'header';
    if (el.closest('footer')) return 'footer';
    if (el.closest('.hero, .bp-hero')) return 'hero';
    var section = el.closest('section[id]');
    return section ? section.id : 'page_body';
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    var href = a.getAttribute('href');
    if (/^https:\/\/wa\.me\//.test(href)) track('whatsapp_click', { button_location: place(a) });
    else if (/^mailto:/.test(href)) track('email_click', { button_location: place(a) });
    else if (/^\/?#demo$/.test(href)) track('book_demo_click', { button_location: place(a) });
  }, true);

  var form = document.getElementById('form');
  if (!form) return;

  var started = false, reachedDetails = false, booked = false;
  form.addEventListener('change', function () {
    if (started) return;
    started = true;
    track('demo_form_start');
  });
  // The page announces these two steps itself, because only it knows that the answers were valid.
  document.addEventListener('demo:details', function () {
    if (reachedDetails) return;
    reachedDetails = true;
    track('demo_form_details');
  });
  document.addEventListener('demo:booked', function () {
    if (booked) return; // editing and resubmitting is still one enquiry
    booked = true;
    track('generate_lead', { lead_source: 'demo_form' });
  });
})();
