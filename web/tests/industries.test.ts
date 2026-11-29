import test from 'node:test';
import assert from 'node:assert/strict';
import { buildIndustrySearchIndex, buildSearchIndex, buildSiteSearchIndex, industries, industryProgress, topics, modules, routes, sources, readDocument } from '../src/lib/content';
import { createSiteSearch, parseSiteSearchIndex, isKnowledgeSearchItem, sitePath, type IndustrySearchItem } from '../src/lib/navigation';
import { renderMarkdown } from '../src/lib/markdown';
import { GET } from '../src/pages/site-search-index.json.js';

test('行业独立登记并关联既有基础主题，不改变模块维度', () => {
  assert.ok(industries.length > 0);
  const ids = new Set(industries.map(industry => industry.id));
  assert.equal(ids.size, industries.length);
  assert.ok(modules.every(module => !ids.has(module.id)));
  assert.ok(topics.every(topic => !ids.has(topic.module)));
  for (const industry of industries) {
    assert.ok(industry.topic_ids.every(identity => topics.some(topic => topic.id === identity)));
    assert.ok(industry.source_ids.every(identity => sources.some(source => source.id === identity)));
    assert.equal(routes[industry.page], `/industries/${industry.id}/`);
  }
});

test('进展卡的锚点精确指向实际渲染后的行业正文', async () => {
  for (const industry of industries) {
    const rendered = await renderMarkdown(readDocument(industry.page), industry.page, routes);
    const headings = new Set(rendered.headings.map(heading => heading.id));
    const entries = industryProgress.filter(entry => entry.industry === industry.id);
    assert.ok(entries.length > 0);
    for (const entry of entries) {
      assert.ok(headings.has(entry.anchor), `${entry.id}: ${entry.anchor}`);
      assert.ok(entry.boundary.length > 10);
    }
  }
});

test('站点索引明确区分行业，原基础搜索保持原主题数量', () => {
  const knowledge = buildSearchIndex();
  const index = parseSiteSearchIndex(buildSiteSearchIndex());
  assert.equal(knowledge.length, topics.length);
  assert.equal(index.length, topics.length + industries.length);
  assert.deepEqual(index.filter(isKnowledgeSearchItem), knowledge);
  for (const row of buildIndustrySearchIndex()) {
    assert.equal(row.kind, 'industry');
    assert.equal('module' in row, false);
    assert.equal(row.url, sitePath(`/industries/${row.industry}/`));
    assert.ok(row.text.includes('系统拆解'));
  }
});

test('行业搜索覆盖名称、英文、正文及进展，不把它伪装为模块', () => {
  const search = createSiteSearch(parseSiteSearchIndex(buildSiteSearchIndex()));
  assert.ok(search('自动驾驶').some(row => row.id === 'industry-autonomous-driving'));
  assert.ok(search('embodied intelligence').some(row => row.id === 'industry-embodied-intelligence'));
  assert.ok(search('ＧＲ００Ｔ　２').some(row => row.id === 'industry-embodied-intelligence'));
  assert.ok(search('OPD').some(row => row.id === 'on-policy-distillation'));
  assert.equal(search('automotive-does-not-exist-unique').length, 0);
});

test('图片视频生成：中英文与方法关键词均可检索，仍保持独立行业类型', () => {
  const search = createSiteSearch(parseSiteSearchIndex(buildSiteSearchIndex()));
  for (const query of ['文生图', '文生视频', 'text-to-image', 'image video generation', 'DiT', 'Flow Matching', 'MSBench']) {
    assert.ok(search(query).some(row => row.id === 'industry-image-video-generation'), query);
  }
  const index = buildIndustrySearchIndex();
  const media = index.find(row => row.industry === 'image-video-generation')!;
  assert.equal(media.kind, 'industry');
  assert.equal(media.url, sitePath('/industries/image-video-generation/'));
  assert.equal('module' in media, false);
});

test('视觉生成：所有新增公式可渲染而非作为错误源码展示', async () => {
  const industry = industries.find(row => row.id === 'image-video-generation')!;
  const rendered = await renderMarkdown(readDocument(industry.page), industry.page, routes);
  assert.ok(rendered.html.includes('class="katex'));
  assert.equal(rendered.html.includes('katex-error'), false);
  assert.ok(rendered.html.includes('/llm-systems-wiki/industry-image-video-generation.svg'));
});

test('站点索引拒绝跨维度混淆、注入链接、未知类型与ID碰撞', () => {
  const entry: IndustrySearchItem = buildIndustrySearchIndex()[0];
  const malformed = [
    null,
    { ...entry, kind: 'module' },
    { ...entry, module: 'training' },
    { ...entry, url: 'javascript:alert(1)' },
    { ...entry, url: 'https://example.org/industries/autonomous-driving/' },
    { ...entry, url: sitePath('/read/autonomous-driving/') },
    { ...entry, industry: '../training' },
    { ...entry, id: entry.industry },
    { ...entry, keywords: [null] },
  ];
  for (const row of malformed) assert.throws(() => parseSiteSearchIndex([row]));
  assert.throws(() => parseSiteSearchIndex([entry, entry]));
  assert.throws(() => parseSiteSearchIndex({ entries: [] }));
});

test('组合搜索接口返回两类已校验的站内结果', async () => {
  const response = GET();
  assert.equal(response.status, 200);
  assert.match(response.headers.get('content-type')!, /application\/json/);
  const index = parseSiteSearchIndex(await response.json());
  assert.equal(index.filter(row => !isKnowledgeSearchItem(row)).length, industries.length);
});
