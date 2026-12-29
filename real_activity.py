import re
from pathlib import Path

p = Path("app/templates/dashboard/dashboard.html")
new = '''<div class="timeline">
                    {% for doc in notifications %}
                    <div class="timeline-item">
                        <i class="fa-solid fa-upload"></i>
                        <div>
                            <h4 style="overflow-wrap:anywhere">{{ doc.original_name }} uploaded</h4>
                            <p>{{ doc.uploaded_at.strftime('%d %b %Y, %H:%M') ~ ' UTC' if doc.uploaded_at else '' }}</p>
                        </div>
                    </div>
                    {% else %}
                    <p>No activity yet.</p>
                    {% endfor %}
                </div>'''

html = p.read_text()
pattern = r'<div class="timeline">(?:\s*<div class="timeline-item">.*?</div>\s*</div>)+\s*</div>'
html, count = re.subn(pattern, lambda m: new, html, count=1, flags=re.S)
if count:
    p.write_text(html)
print("updated" if count else "not found, nothing changed")