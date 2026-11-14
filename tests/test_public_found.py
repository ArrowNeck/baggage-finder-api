from tests.conftest import API, auth, create_bag, register


async def test_found_report_saves_the_chat_conversation_id(client):
    t = await register(client)
    bag = await create_bag(client, t)
    qr = f"{API}/public/qr/{bag['token_id']}"

    # The finder's first chat message starts the conversation.
    chat = await client.post(f"{qr}/chat/messages", json={"message": "I found your bag"})
    assert chat.status_code == 201, chat.text
    conversation_id = chat.json()["conversation_id"]

    # The "found" report then links itself to that conversation.
    found = await client.post(f"{qr}/found", json={"conversation_id": conversation_id})
    assert found.status_code == 202, found.text

    events = await client.get(f"{API}/baggage/{bag['id']}/events", headers=auth(t))
    assert events.status_code == 200, events.text
    report = next(e for e in events.json() if e["kind"] == "found")
    assert report["conversation_id"] == conversation_id
