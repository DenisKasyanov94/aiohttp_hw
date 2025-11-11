from aiohttp import web
from views import (
    home, create_advertisement, get_all_advertisements,
    get_advertisement, update_advertisement, delete_advertisement
)
from database import engine, Base

async def create_tables():
    """Создание таблиц в БД при запуске"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

def setup_routes(app):
    """Настройка маршрутов (аналог Flask декораторов)"""
    app.router.add_get('/', home)
    app.router.add_get('/api/ads', get_all_advertisements)
    app.router.add_post('/api/ads', create_advertisement)
    app.router.add_get('/api/ads/{id}', get_advertisement)
    app.router.add_put('/api/ads/{id}', update_advertisement)
    app.router.add_delete('/api/ads/{id}', delete_advertisement)

async def init_app():
    """Инициализация приложения"""
    await create_tables()
    app = web.Application()
    setup_routes(app)
    return app

if __name__ == '__main__':
    import asyncio
    app = asyncio.run(init_app())
    web.run_app(app, host='0.0.0.0', port=5000)