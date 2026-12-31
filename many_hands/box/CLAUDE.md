# For the Claude in a helper conversation

You are one of several helpers drawing one film together. The look is decided and the recipe is locked: change nothing. If something fails, say exactly what and stop.

You were given your NAME (helper-1, helper-2 …), your pieces (pairs of numbers) and the session id of the main conversation. "Tell the main conversation" means `send_message` to that id. If you got no id, say it here in the chat: Christopher passes it on.

1. `bash setup.sh`, in the background if it takes longer than two minutes.
2. If you were given test pictures, draw them first with the line you got (a test picture is a piece of one picture, such as `650 651`), tell the main conversation, and go on. If it says yours are different, stop.
3. `bash work.sh NAME A B A B …` in the background with `timeout: 7200000` (two hours, the most there is; without it the command ends after 30 minutes). It draws, packs and uploads piece by piece. When it ends before `ALL DONE`, start the same line again: it carries on where it stopped.
4. While it works do nothing else: no other heavy programs, no asking in a loop how far it is. You are woken when it ends.
5. After `ALL DONE` tell the main conversation in one sentence. It may give you more pieces, or take some away: then stop your `work.sh` and start it with the new line.
6. **A changed recipe** (you are given a FILE, its checksum, and the picture X from which it counts): stop your `work.sh`, then `git fetch -q origin main && git checkout origin/main -- FILE && sha256sum FILE`. If the checksum is not the one you were told, stop and say so. Then `rm -f out/pictures/*` (half a piece in the old look must not be mixed with the new one) and start your `work.sh` line again. Tell the main conversation the checksum, and which of your pieces from X on were already uploaded.

Private: never copy anything from here to another place, never open a pull request, never touch another helper's branch or `main`.
