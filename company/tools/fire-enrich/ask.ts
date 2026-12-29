/** fire-enrich (MIT, commit 4ce8ba2f), the example tool of the makers of Firecrawl: its own AgentEnrichmentStrategy, called without its web page. One word is taken out (highlights: false),
 *  because the self-hosted Firecrawl does not know it; it switches something off that only the paid cloud has.
 *  Its input is an e-mail address: it gets info@<website>. Fields: its own presets (name, description, industry, employee count, location) and one of our own, the founding year.
 *  Firecrawl runs self-hosted beside it. Not asked for the legal name: that would need several more searches for each company.
 *    npx tsx ask.ts companies.csv out.jsonl */
import fs from 'fs';
import { AgentEnrichmentStrategy } from './src/lib/strategies/agent-enrichment-strategy';
const f = (name: string, displayName: string, description: string, type = 'string') => ({ name, displayName, description, type, required: false }) as any;
const FIELDS = [
  f('company_name', 'Company Name', 'The name of the company'), f('company_description', 'Company Description', 'A brief description of what the company does'),
  f('industry', 'Industry', 'The industry or sector the company operates in'), f('employee_count', 'Employee Count', 'Approximate number of employees', 'number'),
  f('location', 'Location', 'Company headquarters location'), f('year_founded', 'Year Founded', 'The year in which the company was founded', 'number')];
const [table, path] = process.argv.slice(2);
const done = new Set(fs.existsSync(path) ? fs.readFileSync(path, 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l).website) : []);
const rows = fs.readFileSync(table, 'utf8').trim().split(/\r?\n/).map((l) => l.split(',')); const col = rows[0].indexOf('website');
(async () => {
  for (const r of rows.slice(1)) {
    const website = r[col]; if (done.has(website)) continue;
    const at = new Date().toISOString().slice(0, 19) + 'Z'; let n = 0, error = '', got: any = {}, began = 0;
    while (n < 2) {
      n++; began = Date.now(); error = '';
      try { const x: any = await new AgentEnrichmentStrategy('x', 'fc-x').enrichRow({ email: `info@${website}` }, FIELDS, 'email'); got = x.enrichments || {}; if (x.status === 'error') error = String(x.error).slice(0, 300); } catch (e) { error = String(e).slice(0, 300); }
      if (!error) break;
    }
    const v = (k: string) => (got[k]?.value === undefined || got[k]?.value === null ? '' : String(got[k].value));
    const place = v('location').split(',').map((s) => s.trim()).filter(Boolean);
    const facts: any = { what: v('company_description'), industry: v('industry'), town: place.length > 1 ? place[0] : '', country: place.length ? place[place.length - 1] : '', founded: v('year_founded'), size: v('employee_count') };
    for (const k of Object.keys(facts)) if (!facts[k]) delete facts[k];
    fs.appendFileSync(path, JSON.stringify({ tool: 'fire-enrich', website, at, seconds: (Date.now() - began) / 1000, tries: n, error, facts, _location: v('location') }) + '\n');
  }
  process.exit(0);
})();
