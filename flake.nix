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

        pythonWithPackages = pkgs.python3.withPackages (ps: with ps; [
          (ps.buildPythonPackage rec {
            pname = "scalenx";
            version = "2025.11.15.34";
            src = ps.fetchPypi {
              inherit pname version;
              sha256 = "sha256-hctBmNfS8d2n4Kon5MEsjsdd6vCWSBhsDL5YZOCABPU=";
            };
            doCheck = false;
            propagatedBuildInputs = [ ps.pillow ];
          })
        ]);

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

          configureFlags = [ "--prefix=${placeholder "out"}" ];

          # Use default install which properly handles library dependencies
        };

        xbrzscale = pkgs.stdenv.mkDerivation {
          pname = "xbrzscale";
          version = "unstable-2020-05-30";

          src = pkgs.fetchFromGitHub {
            owner = "atheros";
            repo = "xbrzscale";
            rev = "a2d8dce723e8fab548bf8460b46eeebfc64abca6";
            sha256 = "sha256-DQbwU7ZnaWqqoeUrfuRCkej/gVAWbSlEI62CJReLK2A=";
          };

          buildInputs = with pkgs; [ SDL2 SDL2_image ];
          nativeBuildInputs = with pkgs; [ pkg-config ];

          buildPhase = ''
            make
          '';

          installPhase = ''
            mkdir -p $out/bin
            cp xbrzscale $out/bin/
          '';
        };
      in
      {
        devShells.default = pkgs.mkShell {
          buildInputs = with pkgs; [
            pythonWithPackages
            imagemagick
            waifu2x-converter-cpp
            realesrgan-ncnn-vulkan
            hqx
            xbrzscale
          ];

          shellHook = ''
            echo "Pixel art upscaling environment loaded"
            echo "Available tools:"
            echo "  - Python: $(python --version)"
            echo "  - ImageMagick: $(magick --version | head -n1)"
            echo "  - waifu2x-converter-cpp: $(waifu2x-converter-cpp --version 2>&1 | head -n1 || echo 'installed')"
            echo "  - realesrgan-ncnn-vulkan: installed"
            echo "  - hqx: installed"
          '';
        };
      }
    );
}
