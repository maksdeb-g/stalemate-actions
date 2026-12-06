async function publishPullRequestSummary({ github, core, context, report }) {
  const marker = '<!-- stalemate-actions:summary -->';
  const summary = report.summary;
  const decisions = report.decisions || [];
  const candidates = decisions.filter(item =>
    item.classification === 'stale' || item.classification === 'review'
  );
  const clean = value => String(value ?? '')
    .split('|').join('/')
    .split(String.fromCharCode(10)).join(' ');

  const lines = [
    marker,
    '## StaleMate documentation analysis',
    '',
    `**Result:** ${candidates.length ? 'Findings' : 'Completed'}  `,
    `**Sections:** ${summary.section_count} · **Stale:** ${summary.stale_count} · **Review:** ${summary.review_count}`,
    '',
    'StaleMate findings are advisory evidence for human review; they do not establish that documentation is incorrect.',
  ];
  if (candidates.length) {
    lines.push('', '### Findings');
    for (const item of candidates.slice(0, 20)) {
      lines.push(`- **${item.classification} — ${clean(item.section_id)}:** ${clean(item.explanation)}`);
    }
    if (candidates.length > 20) {
      lines.push('', `_Showing 20 of ${candidates.length} findings. See the workflow outputs for the complete evidence report._`);
    }
  } else {
    lines.push('', 'No stale sections or review candidates were identified.');
  }

  const body = lines.join('\n');
  const { owner, repo } = context.repo;
  const issue_number = context.issue.number;
  try {
    const comments = await github.paginate(github.rest.issues.listComments, {
      owner, repo, issue_number, per_page: 100
    });
    const existing = comments.find(comment =>
      comment.user?.type === 'Bot' && comment.body?.includes(marker)
    );
    if (existing) {
      await github.rest.issues.updateComment({ owner, repo, comment_id: existing.id, body });
      core.info(`Updated StaleMate summary comment #${existing.id}.`);
    } else {
      const created = await github.rest.issues.createComment({ owner, repo, issue_number, body });
      core.info(`Created StaleMate summary comment #${created.data.id}.`);
    }
  } catch (error) {
    if (error.status === 403 || error.status === 404) {
      core.warning('Could not publish the StaleMate comment. Ensure the workflow grants pull-requests: write (or issues: write) to GITHUB_TOKEN. Analysis outputs and the job summary are still available.');
      return;
    }
    throw error;
  }
}

module.exports = { publishPullRequestSummary };
