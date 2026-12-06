const test = require('node:test');
const assert = require('node:assert/strict');
const { publishPullRequestSummary } = require('../scripts/publish-pr-comment');

const report = {
  summary: { section_count: 1, stale_count: 1, review_count: 0 },
  decisions: [{ classification: 'stale', section_id: 'guide.md::old_api', explanation: 'API changed' }]
};

function mocks(comments = []) {
  const calls = { created: [], updated: [], warnings: [] };
  const github = {
    paginate: async () => comments,
    rest: { issues: {
      listComments: () => {},
      createComment: async args => { calls.created.push(args); return { data: { id: 42 } }; },
      updateComment: async args => { calls.updated.push(args); }
    } }
  };
  const core = { info() {}, warning: message => calls.warnings.push(message) };
  const context = { repo: { owner: 'owner', repo: 'repo' }, issue: { number: 7 } };
  return { github, core, context, calls };
}

test('creates a managed summary when one does not exist', async () => {
  const m = mocks();
  await publishPullRequestSummary({ ...m, report });
  assert.equal(m.calls.created.length, 1);
  assert.match(m.calls.created[0].body, /guide\.md::old_api/);
});

test('updates the existing managed bot comment instead of duplicating it', async () => {
  const marker = '<!-- stalemate-actions:summary -->';
  const m = mocks([{ id: 9, user: { type: 'Bot' }, body: marker }]);
  await publishPullRequestSummary({ ...m, report });
  assert.equal(m.calls.updated.length, 1);
  assert.equal(m.calls.updated[0].comment_id, 9);
  assert.equal(m.calls.created.length, 0);
});

test('warns and preserves success when GitHub denies comment permissions', async () => {
  const m = mocks();
  m.github.paginate = async () => { const error = new Error('forbidden'); error.status = 403; throw error; };
  await publishPullRequestSummary({ ...m, report });
  assert.equal(m.calls.warnings.length, 1);
});

test('propagates unexpected GitHub API errors', async () => {
  const m = mocks();
  m.github.paginate = async () => { const error = new Error('server error'); error.status = 500; throw error; };
  await assert.rejects(() => publishPullRequestSummary({ ...m, report }), /server error/);
});
