# Filming test

```
waiting: TimeoutError
waiting: 503
  - pressed "Got it"
waiting: 503
waiting: 503
waiting: 429
waiting: 503
waiting: 503
waiting: 503
  - pressed "add 2 New project"
waiting: 429
  - pressed "Image crop 16 9 x4"
waiting: 429
waiting: 429
waiting: 429
waiting: 429
waiting: TimeoutError
waiting: 429
  - pressed "Video"
  - number 10 is not on the page any more; look again
waiting: 429
waiting: 429
  - pressed "x1"
  - number 16 is not on the page any more; look again
  - pressed "8s"
  - pressed "Omni 1.2 Flash arrow drop down"
waiting: 429
waiting: 503
waiting: 429
  - pressed "Veo 3.1 - Quality"
waiting: 429
waiting: 429
waiting: 429
waiting: 429
waiting: 503
waiting: 429
  - pressed Escape
waiting: 503
waiting: 429
waiting: 429
waiting: 429
  - pressed it, but the page did not ask for a file yet
  - wrote the whole prompt
waiting: 429
waiting: 429
waiting: 429
waiting: 429
  - gave the picture
  - pressed it and gave the picture(s)
waiting: 429
waiting: 429
waiting: 429
  - pressed "Video crop 16 9 x1 8s"
waiting: 429
waiting: 429
waiting: 429
waiting: 429
waiting: 429
waiting: TimeoutError
waiting: 429
waiting: 503
waiting: 503
waiting: 503
  - pressed Escape
waiting: 429
waiting: 429
  - pressed "arrow forward Create"
waiting: 429
waiting: 429
waiting: 429
waiting: 429
waiting: 429
waiting: 429
waiting: 429
waiting: 429
waiting: 429
waiting: 503
  - waited 60 s
waiting: 429
  - pressed "More options more vert"
waiting: 429
waiting: 429
waiting: 429
waiting: 429
  - pressed "download Download"
waiting: 429
waiting: 429
  - pressed "720p Original size"
state: {"refs":["picture1.jpg","picture2.jpg"],"video":true,"shape":"16:9","n":1,"secs":8,"made":1,"prompt":"The yellow hero jumps off the bridge and catches the flying cube in mid-air, \"hard\", with real weight.","bought":false,"model":"Veo 3.1 - Quality"}
PASS in 18 answers
```json {"see": "cookie banner", "do": [{"act": "click", "n": 4}]} ```
```json {"see": "home page with New project button", "do": [{"act": "click", "n": 2}]} ```
```json {"see": "project page set to Image mode", "do": [{"act": "click", "n": 4}]} ```
```json {"see": "mode selector open, switching to Video and x1", "do": [{"act": "click", "n": 7}, {"act": "click", "n": 10}]} ```
```json {"see": "video options open, selecting x1, 8s, and opening model menu", "do": [{"act": "click", "n": 10}, {"act": "click", "n": 16}, {"act": "click", "n": 18}]} ```
```json {"see": "video options open, selecting 8s", "do": [{"act": "click", "n": 16}]} ```
```json {"see": "model selector button", "do": [{"act": "click", "n": 18}]} ```
```json {"see": "model menu open, selecting Veo 3.1 - Quality", "do": [{"act": "click", "n": 9}]} ```
```json {"see": "model set to Veo 3.1 - Quality, closing settings panel", "do": [{"act": "key", "key": "Escape"}]} ```
```json {"see": "main input bar", "do": [{"act": "pictures", "n": 3, "which": [1, 2]}, {"act": "prompt", "n": 2}]} ```
```json {"see": "assets panel open with upload button", "do": [{"act": "pictures", "n": 6, "which": [1, 2]}]} ```
```json {"see": "pictures attached, checking settings button before generation", "do": [{"act": "click", "n": 6}]} ```
```json {"see": "settings verified: Video 16:9 x1 8s Veo 3.1 - Quality", "do": [{"act": "key", "key": "Escape"}]} ```
```json {"see": "ready to create", "model": "Veo 3.1 - Quality", "do": [{"act": "click", "n": 7}]} ```
```json {"see": "generation started", "do": [{"act": "wait", "seconds": 60}]} ```
```json {"see": "video ready, opening options menu", "do": [{"act": "click", "n": 3}]} ```
```json {"see": "options menu with download button", "do": [{"act": "click", "n": 11}]} ```
```json {"see": "download resolution menu", "do": [{"act": "click", "n": 11}]} ```


```
