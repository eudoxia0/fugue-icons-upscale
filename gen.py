#!/usr/bin/env python

ICONS: list[str] = [
    "arrow-branch-270",
    "battery-charge",
    "block",
    "blue-document-pdf",
    "calendar",
    "color",
    "pill--plus",
    "pill",
]

with open("Makefile", "w") as f:
    f.write(".PHONY: default all\n")
    f.write("default: all\n\n")

    all_targets: set[str] = set()

    def target(name, deps, cmds, phony: bool = False):
        if phony:
            f.write(f".PHONY: {name}\n")
        f.write(f"{name}: {' '.join(deps)}\n")
        for c in cmds:
            f.write(f"\t{c}\n")
        f.write("\n")

    for i in ICONS:
        for scale in [200, 400, 600]:
            input: str = f"in/{i}.png"
            output: str = f"out/imagemagick/{i}-{scale}.png"
            cmds: list[str] = [
                "mkdir -p out/imagemagick",
                f"magick {input} -filter point -resize {scale}% {output}"
            ]
            all_targets.add(output)
            target(output, [input], cmds)

    target("all", all_targets, [], True)

    target("clean", [], ["rm -rf out"], True)
