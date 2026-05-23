# Apple Icon And Store Asset Presets

Use this reference when the user asks for Apple platform icon, store, Spotlight,
Settings, notification, menu bar, or app branding output. Prefer natural-language
preset selection over asking the user to remember command-line sizing details.

Sources checked:

- Apple HIG, App icons: https://developer.apple.com/design/human-interface-guidelines/app-icons
- Icon Composer: https://developer.apple.com/icon-composer/
- Apple Xcode documentation, configuring app icons with asset catalogs: https://developer.apple.com/documentation/xcode/configuring-your-app-icon
- Apple App Store Connect screenshot specifications: https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications
- Apple AppKit documentation, `NSSquareStatusItemLength`: https://developer.apple.com/documentation/appkit/nsstatusitem/length
- Apple Technical Q&A QA1686 for legacy iPhone, iPad, Apple Watch, and iMessage icon slots: https://developer.apple.com/library/archive/qa/qa1686/_index.html

## Modern App Icon Source Presets

Apple's current guidance favors a single high-resolution/layered source that
Xcode or Icon Composer scales into system locations like Home Screen, Settings,
search results, notifications, Dock, and App Store.

| Natural language | Preset | Canvas | Notes |
| --- | --- | ---: | --- |
| iOS app icon, iPad app icon, macOS app icon, universal Apple app icon | `apple-app-icon-source` | `1024x1024` | Square source. System masks iOS/iPadOS/macOS to rounded rectangle. Supports default/dark/clear/tinted appearances on supported platforms. |
| visionOS app icon | `visionos-app-icon-source` | `1024x1024` | Square layout, circular system mask, layered/3D style. |
| watchOS app icon | `watchos-app-icon-source` | `1088x1088` | Square layout, circular system mask, layered style. Avoid pure black backgrounds. |
| tvOS app icon | `tvos-app-icon-source` | `800x480` | Landscape rectangular layout, layered/parallax style. Keep a safe zone because focus motion can crop edges. |

Default fitting for source icons:

- Prefer opaque backgrounds for App Store/app icons; transparent output is only for in-app symbols, menu bar icons, or when explicitly requested.
- If extracting a subject onto an icon canvas, keep a conservative safe zone (`contain` with 10-15% margin) unless the user asks for a fuller mark.
- For tvOS, keep more edge safety than other platforms.

## macOS App Icon Asset Catalog Slots

Use this preset when the user asks for a classic `.appiconset`, `.iconset`,
Dock icon, Finder icon, Launchpad icon, or explicit macOS icon sizes.

Preset: `mac-app-iconset`

| Slot | Pixel output |
| --- | ---: |
| `16x16@1x` | `16x16` |
| `16x16@2x` | `32x32` |
| `32x32@1x` | `32x32` |
| `32x32@2x` | `64x64` |
| `128x128@1x` | `128x128` |
| `128x128@2x` | `256x256` |
| `256x256@1x` | `256x256` |
| `256x256@2x` | `512x512` |
| `512x512@1x` | `512x512` |
| `512x512@2x` | `1024x1024` |

## macOS Menu Bar / Status Item

Use when the user says: Mac menu bar icon, status item icon, status bar icon,
or MenuBarExtra icon.

Preset: `mac-menu-bar-icon`

| Slot | Pixel output | Default visual rule |
| --- | ---: | --- |
| `22pt@1x` | `22x22` | visible width about `20px` |
| `22pt@2x` | `44x44` | visible width about `40px` |
| `22pt@3x` | `66x66` | visible width about `60px` |

Notes:

- AppKit defines `NSSquareStatusItemLength` as a status item length equal to the status bar thickness; it does not require one fixed PNG pixel size.
- Use template-friendly monochrome transparent PNGs unless the user requests full color.
- For horizontal subjects, fitting by visible width produces better visual weight than a generic 15% contain margin.

## App Store Screenshots / Store Main Images

These are screenshots/product-page images, not app icons. Use when the user says
Mac App Store product page image, App Store screenshot, product page image, or
store screenshot.

Preset: `mac-app-store-screenshots`

| Platform | Pixel outputs |
| --- | --- |
| iPhone 6.9" | `1260x2736`, `2736x1260`, `1290x2796`, `2796x1290`, `1320x2868`, `2868x1320` |
| iPhone 6.5" | `1284x2778`, `2778x1284`, `1242x2688`, `2688x1242` |
| iPhone 6.3" | `1179x2556`, `2556x1179`, `1206x2622`, `2622x1206` |
| iPhone 6.1" | `1170x2532`, `2532x1170`, `1125x2436`, `2436x1125`, `1080x2340`, `2340x1080` |
| iPhone 5.5" | `1242x2208`, `2208x1242` |
| iPhone 4.7" | `750x1334`, `1334x750` |
| iPhone 4" | `640x1096`, `640x1136`, `1136x600`, `1136x640` |
| iPhone 3.5" | `640x920`, `640x960`, `960x600`, `960x640` |
| iPad 13" | `2064x2752`, `2752x2064`, `2048x2732`, `2732x2048` |
| iPad 12.9" | `2048x2732`, `2732x2048` |
| iPad 11" | `1488x2266`, `2266x1488`, `1668x2420`, `2420x1668`, `1668x2388`, `2388x1668`, `1640x2360`, `2360x1640` |
| iPad 10.5" | `1668x2224`, `2224x1668` |
| iPad 9.7" | `1536x2008`, `1536x2048`, `2048x1496`, `2048x1536`, `768x1004`, `768x1024`, `1024x748`, `1024x768` |
| Mac | `1280x800`, `1440x900`, `2560x1600`, `2880x1800` |
| Apple TV | `1920x1080`, `3840x2160` |
| Apple Vision Pro | `3840x2160` |
| Apple Watch | `422x514`, `410x502`, `416x496`, `396x484`, `368x448`, `312x390` |

Preset names:

- `iphone-store-screenshots`
- `ipad-store-screenshots`
- `mac-app-store-screenshots`
- `apple-tv-store-screenshots`
- `visionos-store-screenshot`
- `watch-store-screenshots`

Screenshot requirements can change with new hardware. Keep these presets updated
from App Store Connect when Apple adds new device families.

## iOS / iPadOS Legacy And Explicit App Icon Slots

Modern projects can often provide the 1024px source and let Xcode generate
variants. Use this table when the user explicitly asks for Spotlight, Settings,
Notification, or full explicit iOS/iPad icon assets.

Preset: `ios-ipados-iconset`

| Usage | Point slot | Scales / pixel outputs |
| --- | ---: | --- |
| iPhone notification | `20x20` | `@2x=40x40`, `@3x=60x60` |
| iPad notification | `20x20` | `@1x=20x20`, `@2x=40x40` |
| Settings | `29x29` | `@1x=29x29`, `@2x=58x58`, `@3x=87x87` |
| Spotlight | `40x40` | `@1x=40x40`, `@2x=80x80`, `@3x=120x120` |
| iPhone app | `60x60` | `@2x=120x120`, `@3x=180x180` |
| iPad app | `76x76` | `@1x=76x76`, `@2x=152x152` |
| iPad Pro app | `83.5x83.5` | `@2x=167x167` |
| App Store | `1024x1024` | `@1x=1024x1024` |

Legacy pre-iOS 7 slots from QA1686:

- iPhone app: `57x57`, `114x114`
- iPad app: `72x72`, `144x144`
- iPad Spotlight: `50x50`, `100x100`

## watchOS Explicit Slots

Use when the user asks for Apple Watch app icons, notification icons, short-look,
long-look, companion settings icon, or full watchOS legacy slots.

Preset: `watchos-iconset`

| Usage | Pixel output |
| --- | ---: |
| Home Screen / long-look 38mm | `80x80` |
| Long-look 42mm | `88x88` |
| Short-look 38mm | `172x172` |
| Short-look 42mm | `196x196` |
| Notification center 38mm | `48x48` |
| Notification center 42mm | `55x55` |
| Companion app Settings `@2x` | `58x58` |
| Companion app Settings `@3x` | `87x87` |

Modern watchOS source icon: `1088x1088`.

## iMessage / Sticker Pack Icon Slots

Use when the user asks for iMessage app icon, sticker pack icon, Messages App
Store icon, Messages drawer icon, transcript breadcrumb icon, or message bubble
branding.

Preset: `imessage-iconset`

| Usage | Pixel output |
| --- | ---: |
| Messages App Store | `1024x768` |
| App drawer iPhone `@2x` | `120x90` |
| App drawer iPhone `@3x` | `180x135` |
| App drawer iPad `@2x` | `134x100` |
| App drawer iPad Pro `@2x` | `148x110` |
| Breadcrumb `@2x` | `54x40` |
| Breadcrumb `@3x` | `81x60` |
| Management / bubble branding `@2x` | `64x48` |
| Management / bubble branding `@3x` | `96x72` |

Important: iMessage and sticker pack icons must be opaque.

## In-App Brand Mark Presets

These are not Apple system app icons. Use for app home pages, settings headers,
toolbars, sidebars, and custom branding inside an app.

| Natural language | Preset | Pixel outputs | Default visual rule |
| --- | --- | --- | --- |
| In-app logo, settings page logo, header brand mark | `mac-brand-mark-square` | `44x44`, `88x88`, `132x132` | visible width about 80%; transparent allowed |
| Toolbar icon / sidebar icon | `apple-toolbar-symbol` | `16x16`, `32x32`, `48x48` | monochrome/template-friendly |

## Output QA Required For Every Preset

After generating assets, print or summarize:

- output file name
- canvas width and height
- alpha visible bounding box
- visible width/height
- left/top/right/bottom margins in pixels
- left/top/right/bottom margins as percentages

When a subject is wider than tall, vertical margins will naturally exceed
horizontal margins if the output uses `contain` or visible-width fitting. Explain
that explicitly when the user asks about spacing.
