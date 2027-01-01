// SPDX-License-Identifier: MIT
// Preserve Stellaris lunar_forest's pixel patterns (MIT, Copyright (c) 2026 st0x0ef).
// The log rim and the sapling stem share bark colours. Only the exposed wood is celadon.
import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.zip.ZipFile;

class DrawWood {
    private static final Map<Integer, Integer> COLOURS = new HashMap<>();

    private static void palette(String source, String result) {
        String[] from = source.split(" "), to = result.split(" ");
        if (from.length != to.length) throw new IllegalArgumentException(source);
        for (int i = 0; i < from.length; i++) {
            if (COLOURS.put(Integer.parseInt(from[i], 16), Integer.parseInt(to[i], 16)) != null)
                throw new IllegalArgumentException("Duplicate colour " + from[i]);
        }
    }

    public static void main(String[] args) throws IOException {
        // Bark on both the side and the cut face, then the growth rings.
        palette("002238 002840 002b44 003351 003c63 004484", "493b32 564539 5c4d3e 6c5a45 7d6c50 93805b");
        palette("224753 24505f 275666 2f5e76 2d6176 2c6376", "557666 648675 789882 8da995 98b59a 9fbc9e");
        // Saw marks and the lighter bevels on the planks.
        palette("254e62 265165 29586f 2b5b74 316582 3b688d 336d8c", "5c7b6c 668270 76937f 839f8a 90ad97 99b69c a7c1a3");
        // The leaf texture is already coloured and needs no biome tint.
        palette("001e42 00264a 002a4d 002a51 003157 00315e 003559 003761 003c60",
                "22482f 285335 305e3c 35643e 3c7045 407747 43784a 467b4a 49804e");
        palette("003d65 00416e 004670 00517c 005376 006083 006a8f 0079a4",
                "4d8752 518f59 55945f 5c9965 609e60 6caa69 7ab273 8eba75");
        palette("001735 001c3b 002349 002557 003345 00435a 004d6a 005c7d",
                "534336 70583e 397043 407849 46814f 559260 65a369 87bd76");
        try (var jar = new ZipFile(args[0])) {
            for (var name : List.of("log", "log_top", "planks", "leaves", "sapling")) {
                var entry = jar.getEntry("assets/stellaris/textures/block/lunar_forest/lunar_" + name + ".png");
                try (var stream = jar.getInputStream(entry)) {
                    var pixels = ImageIO.read(stream);
                    var out = new BufferedImage(pixels.getWidth(), pixels.getHeight(), BufferedImage.TYPE_INT_ARGB);
                    for (int y = 0; y < pixels.getHeight(); y++) {
                        for (int x = 0; x < pixels.getWidth(); x++) {
                            int pixel = pixels.getRGB(x, y);
                            if ((pixel >>> 24) == 0) continue;
                            Integer rgb = COLOURS.get(pixel & 0xffffff);
                            if (rgb == null) throw new IOException(name + ": unknown colour " + Integer.toHexString(pixel));
                            out.setRGB(x, y, (pixel & 0xff000000) | rgb);
                        }
                    }
                    ImageIO.write(out, "png", Path.of(args[1], "barnarda_c_" + name + ".png").toFile());
                }
            }
        }
    }
}
