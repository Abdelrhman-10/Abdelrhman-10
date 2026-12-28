# How the graphics are made

Every graphic on the profile is drawn from [`content.json`](content.json).

1. Edit `content.json`, for example to change a project's summary or add a skill.
2. Push. The *Draw graphics* workflow redraws `assets/` and commits the result.

To draw them on your own computer:

```bash
pip install fonttools brotli uharfbuzz
python design/build.py
```

Links and image descriptions live in the main `README.md`. When you change a card, update its description there too, because that's what screen readers use.

`repo_banner.py` draws the matching banner for the Power Platform repository.

## Credits

- [Marcellus](https://fonts.google.com/specimen/Marcellus) and [Figtree](https://github.com/erikdkennedy/figtree), SIL Open Font License 1.1, see [`fonts/`](fonts).
- `face_model.json` is the MediaPipe canonical face model, a generic average face, from [google-ai-edge/mediapipe](https://github.com/google-ai-edge/mediapipe), Apache License 2.0.
