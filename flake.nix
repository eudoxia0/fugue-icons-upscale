{
  description = "Pixel art icon upscaling environment";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs = { self, nixpkgs, flake-utils }:
    flake-utils.lib.eachDefaultSystem (system:
      let
        pkgs = nixpkgs.legacyPackages.${system};
      in
      {
        devShells.default = pkgs.mkShell {
          buildInputs = with pkgs; [
            python3
            imagemagick
            waifu2x-converter-cpp
          ];

          shellHook = ''
            echo "Pixel art upscaling environment loaded"
            echo "Available tools:"
            echo "  - Python: $(python --version)"
            echo "  - ImageMagick: $(magick --version | head -n1)"
            echo "  - waifu2x-converter-cpp: $(waifu2x-converter-cpp --version 2>&1 | head -n1 || echo 'installed')"
          '';
        };
      }
    );
}
