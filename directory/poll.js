/* Poll counts: the thumbs-up reactions on each option's GitHub issue, read live from GitHub.
   If they cannot be read, no number is shown. Used by the directory page and the landing page. */
(function () {
  'use strict';
  // poll: counts are the thumbs-up reactions on each option's GitHub issue, read live. Nothing is shown if they cannot be read.
  var doc = document, poll = doc.getElementById('poll');
  if (poll && window.fetch) {
    var pstate = doc.getElementById('pstate');
    var api = 'https://api.github.com/repos/' + poll.getAttribute('data-repo') + '/issues?state=open&per_page=100&labels=' +
      encodeURIComponent(poll.getAttribute('data-label'));
    fetch(api, { headers: { Accept: 'application/vnd.github+json' } }).then(function (r) {
      if (r.status === 403 || r.status === 429) {
        var remaining = r.headers.get('X-RateLimit-Remaining');
        if (remaining === '0') throw new Error('GitHub rate limit reached');
      }
      if (!r.ok) throw new Error('GitHub answered ' + r.status);
      return r.json();
    }).then(function (list) {
      var by = {}, total = 0, seen = 0;
      list.forEach(function (it) { if (!it.pull_request) by[it.number] = (it.reactions && it.reactions['+1']) || 0; });
      var opts = [].slice.call(poll.querySelectorAll('.popt'));
      opts.forEach(function (li) { var n = by[li.getAttribute('data-issue')]; if (typeof n === 'number') { total += n; seen++; } });
      if (seen !== opts.length) throw new Error('some options were not found');
      opts.forEach(function (li) {
        var n = by[li.getAttribute('data-issue')];
        var countEl = li.querySelector('.pcount');
        countEl.textContent = '';
        countEl.appendChild(document.createTextNode(n));
        var small = document.createElement('small');
        small.textContent = (n === 1 ? 'vote' : 'votes');
        countEl.appendChild(small);
        li.querySelector('.pbar i').style.width = (total ? Math.round(100 * n / total) : 0) + '%';
      });
      poll.classList.add('loaded');
      if (pstate) pstate.textContent = total + (total === 1 ? ' vote' : ' votes') + ' so far, counted live from GitHub.';
    }).catch(function () {
      if (pstate) pstate.textContent = 'Live counts could not be loaded just now. Open an option to see its votes.';
    });
  }
})();
