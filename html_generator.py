import html as _html
import os
import webbrowser
from listing import Listing


def generate_html(listings: list[Listing]) -> str:
    sources = sorted(set(l.source for l in listings))
    cards_html = "\n".join(_card(l) for l in listings)
    filter_buttons = "\n".join(
        f'<button class="filter-btn active" data-source="{s}" onclick="toggleSource(this)">{s}</button>'
        for s in sources
    )
    count = len(listings)
    count_text = f'{count} listing{"s" if count != 1 else ""} found'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Used Car Search Results</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #f5f5f5; color: #222; }}
  header {{ background: #1a1a2e; color: white; padding: 1.5rem 2rem; }}
  header h1 {{ font-size: 1.4rem; font-weight: 600; }}
  header p {{ font-size: 0.9rem; opacity: 0.7; margin-top: 0.25rem; }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 0.75rem; align-items: center; padding: 1rem 2rem; background: white; border-bottom: 1px solid #e0e0e0; }}
  .controls label {{ font-size: 0.85rem; font-weight: 600; color: #555; }}
  select {{ padding: 0.4rem 0.75rem; border: 1px solid #ccc; border-radius: 6px; font-size: 0.85rem; cursor: pointer; background: white; }}
  .filter-btn {{ padding: 0.4rem 0.75rem; border: 1px solid #1a1a2e; border-radius: 6px; font-size: 0.85rem; cursor: pointer; background: #1a1a2e; color: white; }}
  .filter-btn.inactive {{ background: white; color: #555; border-color: #ccc; }}
  .grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.25rem; padding: 1.5rem 2rem; }}
  @media (max-width: 900px) {{ .grid {{ grid-template-columns: repeat(2, 1fr); }} }}
  @media (max-width: 560px) {{ .grid {{ grid-template-columns: 1fr; }} }}
  .card {{ background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 1px 4px rgba(0,0,0,0.1); display: flex; flex-direction: column; }}
  .card img {{ width: 100%; height: 200px; object-fit: cover; background: #eee; }}
  .card-body {{ padding: 1rem; flex: 1; display: flex; flex-direction: column; gap: 0.4rem; }}
  .card-title {{ font-weight: 700; font-size: 1rem; }}
  .card-trim {{ font-size: 0.85rem; color: #555; }}
  .card-stats {{ font-size: 0.85rem; color: #444; margin-top: 0.25rem; }}
  .card-price {{ font-size: 1.15rem; font-weight: 700; color: #1a1a2e; margin-top: auto; padding-top: 0.5rem; }}
  .card-footer {{ display: flex; justify-content: space-between; align-items: center; padding: 0.75rem 1rem; border-top: 1px solid #f0f0f0; }}
  .source-badge {{ font-size: 0.75rem; background: #f0f0f0; padding: 0.2rem 0.5rem; border-radius: 4px; color: #555; }}
  .view-link {{ font-size: 0.82rem; font-weight: 600; color: #1a1a2e; text-decoration: none; }}
  .view-link:hover {{ text-decoration: underline; }}
  .hidden {{ display: none !important; }}
</style>
</head>
<body>
<header>
  <h1>Used Car Search Results</h1>
  <p id="count">{count_text}</p>
</header>
<div class="controls">
  <label>Sort:</label>
  <select onchange="sortCards(this.value)">
    <option value="price-asc">Price: Low to High</option>
    <option value="year-desc">Year: Newest First</option>
    <option value="miles-asc">Mileage: Low to High</option>
  </select>
  <label>Filter:</label>
  {filter_buttons}
</div>
<div class="grid" id="grid">
{cards_html}
</div>
<script>
  function sortCards(mode) {{
    const grid = document.getElementById('grid');
    const cards = Array.from(grid.querySelectorAll('.card'));  // all, not :not(.hidden)
    cards.sort((a, b) => {{
      if (mode === 'price-asc') return +a.dataset.price - +b.dataset.price;
      if (mode === 'year-desc') return +b.dataset.year - +a.dataset.year;
      if (mode === 'miles-asc') return +a.dataset.miles - +b.dataset.miles;
      return 0;
    }});
    cards.forEach(c => grid.appendChild(c));
  }}
  function toggleSource(btn) {{
    btn.classList.toggle('inactive');
    const source = btn.dataset.source;
    document.querySelectorAll('.card').forEach(c => {{
      if (c.dataset.source === source) c.classList.toggle('hidden');
    }});
    updateCount();
  }}
  function updateCount() {{
    const visible = document.querySelectorAll('.card:not(.hidden)').length;
    document.getElementById('count').textContent =
      visible + ' listing' + (visible !== 1 ? 's' : '') + ' found';
  }}
</script>
</body>
</html>"""


def save_and_open(listings: list[Listing], path: str = "results.html") -> None:
    html = generate_html(listings)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    webbrowser.open(f"file://{os.path.abspath(path)}")


def _card(l: Listing) -> str:
    safe_source = _html.escape(l.source)
    safe_title  = _html.escape(f"{l.year} {l.make} {l.model}")
    safe_trim   = _html.escape(l.trim)
    safe_img    = _html.escape(l.image_url)
    href = l.listing_url if l.listing_url.startswith(("http://", "https://")) else "#"
    return (
        f'<div class="card" data-source="{safe_source}" data-price="{l.price}"'
        f' data-year="{l.year}" data-miles="{l.miles}">\n'
        f'  <img src="{safe_img}" alt="{safe_title}"'
        f' onerror="this.style.background=\'#ddd\'">\n'
        f'  <div class="card-body">\n'
        f'    <div class="card-title">{safe_title}</div>\n'
        f'    <div class="card-trim">{safe_trim}</div>\n'
        f'    <div class="card-stats">{l.miles:,} mi</div>\n'
        f'    <div class="card-price">${l.price:,}</div>\n'
        f'  </div>\n'
        f'  <div class="card-footer">\n'
        f'    <span class="source-badge">{safe_source}</span>\n'
        f'    <a class="view-link" href="{href}" target="_blank" rel="noopener noreferrer">View Listing →</a>\n'
        f'  </div>\n'
        f'</div>'
    )
