"""Check the LiveKit server answers (Student 4): create a token, create a test exam room,
list rooms, delete the room. Uses the dev keys by default (devkey / secret).

    pip install livekit-api
    python platform/agent/livekit_check.py --url http://127.0.0.1:7880
"""
from __future__ import annotations

import argparse
import asyncio
import os
import time
from datetime import datetime, timezone


def make_token(key: str, secret: str, room: str, identity: str = "examiner-agent") -> str:
    from livekit import api

    return (api.AccessToken(key, secret).with_identity(identity)
            .with_grants(api.VideoGrants(room_join=True, room=room)).to_jwt())


async def check(url: str, key: str, secret: str, room: str) -> int:
    from livekit import api

    token = make_token(key, secret, room)
    print(f"token      ok ({len(token)} chars) for identity examiner-agent, room {room}")
    lk = api.LiveKitAPI(url, key, secret)
    try:
        t0 = time.perf_counter()
        created = await lk.room.create_room(api.CreateRoomRequest(name=room, empty_timeout=60))
        print(f"create     room {created.name} sid={created.sid} ({(time.perf_counter() - t0) * 1000:.0f} ms)")
        rooms = await lk.room.list_rooms(api.ListRoomsRequest())
        names = [r.name for r in rooms.rooms]
        print(f"list       {len(names)} room(s): {', '.join(names)}")
        await lk.room.delete_room(api.DeleteRoomRequest(room=room))
        print(f"delete     room {room}")
    finally:
        await lk.aclose()
    return 0 if room in names else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default=os.environ.get("LIVEKIT_URL", "http://127.0.0.1:7880"))
    ap.add_argument("--key", default=os.environ.get("LIVEKIT_API_KEY", "devkey"))
    ap.add_argument("--secret", default=os.environ.get("LIVEKIT_API_SECRET", "secret"))
    ap.add_argument("--room", default=f"exam-check-{int(time.time())}")
    a = ap.parse_args(argv)
    print(f"livekit_check  {datetime.now(timezone.utc).isoformat(timespec='seconds')}  server={a.url}")
    try:
        rc = asyncio.run(check(a.url, a.key, a.secret, a.room))
    except Exception as e:
        print(f"FAILED: {e}")
        return 1
    print("OK" if rc == 0 else "FAILED: room not listed")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
