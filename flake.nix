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

        hqx = pkgs.stdenv.mkDerivation {
          pname = "hqx";
          version = "1.1";

          src = pkgs.fetchFromGitHub {
            owner = "grom358";
            repo = "hqx";
            rev = "e02c0b7f07eb4b229166302a0d60e44540c876cf";
            sha256 = "sha256-AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=";
          };

          buildInputs = with pkgs; [ libpng ];
          nativeBuildInputs = with pkgs; [ pkg-config ];

          makeFlags = [ "PREFIX=$(out)" ];

          installPhase = ''
            mkdir -p $out/bin
            cp hqx $out/bin/
          '';
        };
      in
      {
        devShells.default = pkgs.mkShell {
          buildInputs = with pkgs; [
            python3
            imagemagick
            waifu2x-converter-cpp
            hqx
          ];

          shellHook = ''
            echo "Pixel art upscaling environment loaded"
            echo "Available tools:"
            echo "  - Python: $(python --version)"
            echo "  - ImageMagick: $(magick --version | head -n1)"
            echo "  - waifu2x-converter-cpp: $(waifu2x-converter-cpp --version 2>&1 | head -n1 || echo 'installed')"
            echo "  - hqx: installed"
          '';
        };
      }
    );
}
