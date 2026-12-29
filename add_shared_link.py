import re
p='app/templates/base_dashboard.html';s=open(p).read()
s,n=re.subn(r'<a href="#">(\s*<i class="fa-solid fa-share-nodes"></i>)',r'''<a href="{{ url_for('dashboard.shared') }}">\1''',s)
open(p,'w').write(s);print('updated' if n else 'not found')