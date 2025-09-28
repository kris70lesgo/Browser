async function fetchTitle() {
  const urlEl = document.getElementById('url');
  const out = document.getElementById('out');

  let url = (urlEl.value || '').trim();
  if (!url) {
    out.innerText = 'Please enter a URL';
    return;
  }

  // normalize simple inputs like "example.com" -> "https://example.com"
  if (!/^https?:\/\//i.test(url)) {
    url = 'https://' + url;
  }

  out.innerText = 'Loading…';
  try {
    const res = await pywebview.api.fetch_title(url);

    // res is expected to be { ok: true, title: "..." } or { ok: false, error: "..." }
    if (res && res.ok) {
      out.innerText = res.title || '(no title found)';
    } else {
      const msg = (res && res.error) ? res.error : JSON.stringify(res);
      out.innerText = 'Error fetching title: ' + msg;
    }
  } catch (err) {
    // fallback for unexpected exceptions
    out.innerText = 'Unexpected error: ' + (err && err.message ? err.message : String(err));
    console.error('fetchTitle error', err);
  }
}
