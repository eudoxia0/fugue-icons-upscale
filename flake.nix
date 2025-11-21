{
  description = "Pixel art icon upscaling environment";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-25.05";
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
            rev = "a1c7d415f4bb7b947c4c2e47faf220b0148f4bac";
            sha256 = "sha256-linClSssNFIVC7oqV+QNYMGM+ycFdzC/6H5H+P2xpY8=";
          };

          buildInputs = with pkgs; [ libpng libdevil ];
          nativeBuildInputs = with pkgs; [ autoconf automake libtool pkg-config ];

          preConfigure = ''
            autoreconf -vi
          '';

          installPhase = ''
            mkdir -p $out/bin
            # Copy the actual binary, not the libtool wrapper
            cp .libs/hqx $out/bin/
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
