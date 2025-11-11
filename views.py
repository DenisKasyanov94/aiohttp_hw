from aiohttp import web
import json
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from models import Advertisement
from database import get_async_session


async def home(request):
    """GET / - Главная страница"""
    return web.json_response({
        'message': 'Advertisement REST API',
        'endpoints': {
            'GET /api/ads': 'Get all advertisements',
            'GET /api/ads/{id}': 'Get advertisement by ID',
            'POST /api/ads': 'Create new advertisement',
            'PUT /api/ads/{id}': 'Update advertisement',
            'DELETE /api/ads/{id}': 'Delete advertisement'
        }
    })


async def create_advertisement(request):
    """POST /api/ads - Создание объявления"""
    try:
        data = await request.json()

        # Проверка обязательных полей (как в Flask)
        if not data:
            return web.json_response({'error': 'No JSON data provided'}, status=400)

        required_fields = ['title', 'description', 'owner']
        for field in required_fields:
            if field not in data or not data[field]:
                return web.json_response({'error': f'Field "{field}" is required'}, status=400)

        # Создание в БД (вместо advertisements[ad_id] = new_ad)
        new_ad = Advertisement(
            title=data['title'],
            description=data['description'],
            owner=data['owner']
        )

        async for session in get_async_session():
            session.add(new_ad)
            await session.commit()
            await session.refresh(new_ad)

        # Ответ ТОЧНО как в Flask
        return web.json_response({
            'id': new_ad.id,
            'title': new_ad.title,
            'description': new_ad.description,
            'creation_date': new_ad.creation_date.isoformat(),
            'owner': new_ad.owner,
            'message': 'Advertisement created successfully'
        }, status=201)

    except json.JSONDecodeError:
        return web.json_response({'error': 'Invalid JSON'}, status=400)
    except SQLAlchemyError as e:
        return web.json_response({'error': f'Database error: {str(e)}'}, status=500)
    except Exception as e:
        return web.json_response({'error': str(e)}, status=500)


async def get_all_advertisements(request):
    """GET /api/ads - Получение всех объявлений"""
    try:
        async for session in get_async_session():
            result = await session.execute(select(Advertisement))
            ads = result.scalars().all()

            # Преобразование как в Flask
            ads_list = [
                {
                    'id': ad.id,
                    'title': ad.title,
                    'description': ad.description,
                    'creation_date': ad.creation_date.isoformat(),
                    'owner': ad.owner
                }
                for ad in ads
            ]

            return web.json_response({
                'count': len(ads_list),
                'advertisements': ads_list
            })

    except SQLAlchemyError as e:
        return web.json_response({'error': f'Database error: {str(e)}'}, status=500)
    except Exception as e:
        return web.json_response({'error': str(e)}, status=500)


async def get_advertisement(request):
    """GET /api/ads/{id} - Получение объявления по ID"""
    try:
        ad_id = int(request.match_info['id'])

        async for session in get_async_session():
            result = await session.execute(
                select(Advertisement).where(Advertisement.id == ad_id)
            )
            ad = result.scalar_one_or_none()

            if not ad:
                return web.json_response({'error': 'Advertisement not found'}, status=404)

            return web.json_response({
                'id': ad.id,
                'title': ad.title,
                'description': ad.description,
                'creation_date': ad.creation_date.isoformat(),
                'owner': ad.owner
            })

    except ValueError:
        return web.json_response({'error': 'Invalid advertisement ID'}, status=400)
    except SQLAlchemyError as e:
        return web.json_response({'error': f'Database error: {str(e)}'}, status=500)
    except Exception as e:
        return web.json_response({'error': str(e)}, status=500)


async def update_advertisement(request):
    """PUT /api/ads/{id} - Обновление объявления"""
    try:
        ad_id = int(request.match_info['id'])
        data = await request.json()

        if not data:
            return web.json_response({'error': 'No JSON data provided'}, status=400)

        async for session in get_async_session():
            result = await session.execute(
                select(Advertisement).where(Advertisement.id == ad_id)
            )
            ad = result.scalar_one_or_none()

            if not ad:
                return web.json_response({'error': 'Advertisement not found'}, status=404)

            # Обновление полей (как в Flask)
            if 'title' in data:
                ad.title = data['title']
            if 'description' in data:
                ad.description = data['description']
            if 'owner' in data:
                ad.owner = data['owner']

            await session.commit()
            await session.refresh(ad)

            return web.json_response({
                'id': ad.id,
                'title': ad.title,
                'description': ad.description,
                'creation_date': ad.creation_date.isoformat(),
                'owner': ad.owner,
                'message': 'Advertisement updated successfully'
            })

    except json.JSONDecodeError:
        return web.json_response({'error': 'Invalid JSON'}, status=400)
    except ValueError:
        return web.json_response({'error': 'Invalid advertisement ID'}, status=400)
    except SQLAlchemyError as e:
        return web.json_response({'error': f'Database error: {str(e)}'}, status=500)
    except Exception as e:
        return web.json_response({'error': str(e)}, status=500)


async def delete_advertisement(request):
    """DELETE /api/ads/{id} - Удаление объявления"""
    try:
        ad_id = int(request.match_info['id'])

        async for session in get_async_session():
            result = await session.execute(
                select(Advertisement).where(Advertisement.id == ad_id)
            )
            ad = result.scalar_one_or_none()

            if not ad:
                return web.json_response({'error': 'Advertisement not found'}, status=404)

            await session.delete(ad)
            await session.commit()

            return web.json_response(
                {'message': 'Advertisement deleted successfully'},
                status=200
            )

    except ValueError:
        return web.json_response({'error': 'Invalid advertisement ID'}, status=400)
    except SQLAlchemyError as e:
        return web.json_response({'error': f'Database error: {str(e)}'}, status=500)
    except Exception as e:
        return web.json_response({'error': str(e)}, status=500)