import json
from aiohttp import web
from models import init_orm, close_orm, AsyncSession, Advertisement
from sqlalchemy.exc import IntegrityError
from aiohttp_pydantic import PydanticView
from schema import CreateAdvertRequest, UpdateAdvertRequest


async def orm_context(app: web.Application):
    print('START')
    await init_orm()
    yield
    print('FINISH')
    await close_orm()
    

@web.middleware
async def session_middleware(request: web.Request, handler):
    async with AsyncSession() as session:
        request.session = session
        result = await handler(request)
        return result


def create_error(error_cls, error_message: str | dict | list):
    error = json.dumps({'error': error_message})
    return error_cls(
        text=error,
        content_type='application/json'
    )


async def get_advert_by_id(session: AsyncSession, advert_id: int):
    advert = await session.get(Advertisement, advert_id)
    if advert is None:
        raise create_error(web.HTTPNotFound, 'Advertisement not found')
    return advert


async def add_advert(session: AsyncSession, advert: Advertisement):
    try:
        session.add(advert)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise create_error(web.HTTPConflict, 'Advertisement already exists')
    

app = web.Application()
app.cleanup_ctx.append(orm_context)
app.middlewares.append(session_middleware)


class AdvertView(PydanticView):

    @property
    def session(self) -> AsyncSession:
        return self.request.session
    
    @property
    def advert_id(self):
        return int(self.request.match_info['advert_id'])
    

    async def get_advert(self) -> Advertisement:
        return await get_advert_by_id(self.session, self.advert_id)
    

    async def get(self):
        advert = await self.get_advert()
        return web.json_response(advert.convert_json)

    async def post(self, json_data: CreateAdvertRequest):
        json_data = await self.request.json()
        advert = Advertisement(
            title=json_data['title'],
            description=json_data['description'],
            author=json_data['author']
        )
        await add_advert(self.session, advert)
        return web.json_response(advert.convert_json)


    async def patch(self, json_data: UpdateAdvertRequest):
        advert = await self.get_advert()
        json_data = await self.request.json()
        if 'title' in json_data:
            advert.title = json_data['title']
        if 'description' in json_data:
            advert.description = json_data['description']
        if 'author' in json_data:
            advert.author = json_data['author']
        await self.session.commit()
        return web.json_response(advert.id_json)

    async def delete(self):
        advert = await self.get_advert()
        await self.session.delete(advert)
        await self.session.commit()
        return web.json_response({'status': 'Advertisement deleted'})


app.add_routes([
    web.post(r"/advertisements/", AdvertView),
    web.get(r"/advertisements/{advert_id:\d+}", AdvertView),
    web.patch(r"/advertisements/{advert_id:\d+}", AdvertView),
    web.delete(r"/advertisements/{advert_id:\d+}", AdvertView),
])

web.run_app(app)
