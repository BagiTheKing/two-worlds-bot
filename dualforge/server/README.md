# The Studio on a server of your own

With this, the phone needs no computer: the Studio, Claude and Gemini run on a small server that is always on.
You do the set-up once, in about 15 minutes. After that everything happens on the phone.

## What you need

- A server with **Ubuntu 24.04**, 4 GB of memory and 40 GB of disk, from any company (or an old laptop with Ubuntu 24.04).
- The free app **Tailscale** on your phone. It is the private road between the phone and the server.
- Your own Claude plan, Gemini plan and GitHub account.

## Set it up

1. Rent the server. When it asks for the "image", choose Ubuntu 24.04. You get an address (four numbers) and a password by mail,
   or you give it an SSH key.
2. Open a terminal on it: `ssh root@THE-ADDRESS` in Terminal or PowerShell, or an SSH app on the phone.
3. Paste this line:

   ```bash
   curl -fsSLo studio.sh https://raw.githubusercontent.com/BagiTheKing/two-worlds-bot/claude/elegant-archimedes-wszq7r/dualforge/server/install.sh && sudo bash studio.sh
   ```

4. It asks for four sign-ins, one after the other: Tailscale, Claude, Gemini, GitHub. Each shows an address to open. Your passwords
   are only written on their own pages, never in the server.
5. It checks that both work, then shows a code. Switch Tailscale on on the phone, point the camera at the code, done.
   Add the page to the home screen and it opens like an app.
6. In Tailscale's page "Machines", open the menu of the server and choose **Disable key expiry**. Otherwise the server leaves your
   private network after some months (180 days unless you changed it) until you sign it in again.

If it stops half way, run the same line again: it goes on where it was.

## Bring your fixes along

"Fix the film" can go on on the server while your computer is off. Do this once:

1. On the computer: "Update the Studio" in Settings, and start it again.
2. There, open "Fix the film", at the bottom "Move my fixes", and press "Pack my fixes". A code appears.
3. On the phone, in the Studio of the server: "Fix the film", at the bottom "Move my fixes", type the code, press "Bring them here".

What is built and what you chose moves along. A fix that was half way has its code written again. After that you can switch the
computer off. The parcel travels over GitHub locked with that code, and is removed when it has arrived. AI clips stay on the computer.

## Later

| Type on the server | What it does |
|---|---|
| `sudo studio link` | link another phone (also in the Studio: Settings) |
| `sudo studio test` | check that Claude and Gemini both work |
| `sudo studio signin claude` | sign in again (or `gemini`, `github`, `tailscale`) |
| `sudo studio update` | the newest Studio, Claude and Gemini |
| `sudo studio log` | what it said lately |

## What is protected, and what is not

- The Studio answers only inside your Tailscale network, and only phones you linked. The internet sees SSH and nothing else.
- It runs as its own user, which cannot manage the server.
- A linked phone can do everything the Studio can. Lost it? Unlink it in Settings (or on another phone) and remove it in Tailscale.
- Your sign-ins and your projects are kept on that server. Use one that only you use, and give it a long password or an SSH key.
- Claude and Gemini work there with your GitHub sign-in, which reaches all your repositories.
