async function fetchTitle() {
    const url = document.getElementById('url').value;
    try {
        const result = await pywebview.api.fetch_title(url);
        document.getElementById('out').innerText = result;
    } catch (e) {
        document.getElementById('out').innerText = 'Error: ' + e;
    }
}
