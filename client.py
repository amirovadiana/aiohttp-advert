import asyncio
import aiohttp


async def main():
    async with aiohttp.ClientSession() as session:
        response = await session.post(
            'http://localhost:8080/advertisements/',
            json={
                'title': 'Piano for sale at a low price',
                'description': 'Here is the description of the advertisement',
                'author': 'Ivanova Svetlana'
            }
        )

        response = await session.post(
            'http://localhost:8080/advertisements/',
            json={
                'title': 'English language course',
                'description': 'Here is the description of the advertisement',
                'author': 'Markov Anton'
            }
        )

        response = await session.post(
            'http://localhost:8080/advertisements/',
            json={
                'title': 'Alabai puppies for sale',
                'description': 'Here is the description of the advertisement',
                'author': 'Steclova Karina'
            }
        )

        response = await session.patch(
            'http://localhost:8080/advertisements/3',
            json={
                'title': 'Alabai puppies for free in good homes',
                'description': 'Here is the description of the advertisement',
                'author': 'Steclova Karina'
            }
        )

        # response = await session.get('http://localhost:8080/advertisements/2')

        # response = await session.post(
        #     'http://localhost:8080/advertisements/',
        #     json={
        #         'description': 'Here is the description of the advertisement',
        #         'author': 'Ivanova Svetlana'
        #     }
        # )

        # response = await session.post(
        #     'http://localhost:8080/advertisements/',
        #     json={
        #         'title': 'Exchange interesting books. We prioritize the following genres: detective stories, classic literature. Editions published no later than 2000 will be considered',
        #         'description': 'Here is the description of the advertisement',
        #         'author': 'Steclova Karina'
        #     }
        # )

        # response = await session.delete('http://localhost:8080/advertisements/1')

        # response = await session.get('http://localhost:8080/advertisements/1')


    print(response.status)
    print(await response.json())
    await session.close()

asyncio.run(main())