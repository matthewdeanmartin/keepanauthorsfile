const sample = document.querySelector('#template');
const examples = {
  project: sample.textContent,
  minimal: '# AUTHORS 0.1\nRen Ito',
  profiles: `# AUTHORS 0.1
# Public identities chosen by authors.

https://stackoverflow.com/users/12345
# | Original example.

@luz@social.example
@ren.example (https://bsky.app/profile/ren.example)

Orbit Studio (https://example.org)
# @organization`
};
const statusLine = document.querySelector('[role=status]');
function updateDownload() {
  document.querySelector('#save').href = 'data:application/octet-stream,' + encodeURIComponent(sample.textContent + '\n');
}
updateDownload();
for (const button of document.querySelectorAll('[data-example]')) {
  button.onclick = () => {
    document.querySelector('[aria-pressed=true]').setAttribute('aria-pressed', 'false');
    button.setAttribute('aria-pressed', 'true');
    sample.textContent = examples[button.dataset.example];
    statusLine.textContent = '';
    updateDownload();
  };
}
document.querySelector('#copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText(sample.textContent + '\n');
    statusLine.textContent = 'Copied!';
  } catch {
    window.getSelection().selectAllChildren(sample);
    statusLine.textContent = 'Selected for copying';
  }
};
