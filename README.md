# Entrelinhas

Microblog de estudo com Django, Django REST Framework, templates e SQLite.

1. Crie um ambiente virtual Python 3.12 e instale com `python -m pip install -r requirements.txt`.
2. Execute `python manage.py migrate` e `python manage.py test`.
3. Rode `python manage.py runserver` e acesse http://127.0.0.1:8000/.
4. Crie duas contas para testar publicações, seguidores, curtidas e comentários. O feed mostra publicações das contas seguidas.

A API usa a sessão do Django. Acesse `/api/posts/`, `/api/posts/feed/` e `/api/people/` com uma conta ativa. Alterações via JavaScript com autenticação por sessão precisam do token CSRF.

Em produção, configure `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS` e `DATABASE_URL` com PostgreSQL persistente. Na Vercel o comando de build executa as migrações. As fotos passam por validação e são armazenadas no próprio banco.
