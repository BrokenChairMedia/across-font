# Across Display

**[Download the desktop font](fonts/AcrossDisplay-Black.ttf) · [Download the web font](fonts/AcrossDisplay-Black.woff2)**

Across Display is a free headline face by BrokenChairMedia. We drew it for the word game Across! and gave it broad shoulders, rounded corners and a little forward lean. Try it on a poster, in a stream overlay or on a title screen.

![Across Display in white and lime on violet, with a large mint question mark, the alphabet and figures](specimen.png)

## Try it out

Download and extract the whole project, then open [index.html](index.html) in your browser. Type your own line, drag the size and spacing controls or switch colors. The preview runs offline and keeps your words in the tab.

On Windows or macOS, open [AcrossDisplay-Black.ttf](fonts/AcrossDisplay-Black.ttf) and choose **Install** or **Install Font**. On Linux, copy it into `~/.local/share/fonts/` and refresh the font cache. Reopen your design app and choose **Across Display** in **Black**.

## Set a headline

The face comes in one weight, **Black 900**. Start at 48 px or larger with normal spacing. The forward angle is already in the letters. The color and shadow in the specimen are optional styling.

Put [AcrossDisplay-Black.woff2](fonts/AcrossDisplay-Black.woff2) in a `fonts` folder next to your stylesheet.

```css
@font-face {
    font-family: "Across Display";
    src: url("fonts/AcrossDisplay-Black.woff2") format("woff2");
    font-style: normal;
    font-weight: 900;
    font-display: swap;
}

.headline {
    font: 900 clamp(3rem, 8vw, 8rem) / 1.04 "Across Display", sans-serif;
    letter-spacing: normal;
}
```

## Character set

Version 1.000 has 76 glyphs and maps 108 Unicode characters. Uppercase and lowercase English letters share the same capital forms. The font includes 0–9, all printable ASCII punctuation, curly quotes, dashes, an ellipsis, the euro sign and a few other marks. Use a fallback font for accented letters and other scripts.

## Build and verify

[build.py](build.py) contains the original drawings and kerning. It needs no other font as input. Use a Python virtual environment with the pinned [requirements](requirements.txt).

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python check.py --rebuild
```

On Windows use `.venv\Scripts\activate` to activate the environment. The check compares the character maps, outlines, metrics, names and kerning, compresses the desktop file to confirm the web file, and rebuilds both in a temporary directory for a byte-by-byte comparison. Run `python build.py` to replace the files in `fonts/` after editing the drawings.

## Free to use

Use Across Display in personal and commercial projects, including streams, games and websites. Keep the [font notice](LICENSE) with any copies of the font files you share. The Across! game logo and artwork are separate.
