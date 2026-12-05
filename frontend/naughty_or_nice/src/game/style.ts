// Shared colours and text styles: the same six inks as the artwork (frontend/art/generate_art.py).
export const INK = {
	ink: 0x1b1618,
	night: 0x20294a,
	pine: 0x2e5e4a,
	berry: 0xb22e34,
	gold: 0xd9a240,
	snow: 0xf2e7d2,
} as const;

export const FONT_FAMILY = 'serif';

export const textStyle = (size: number, fill: number = INK.snow, stroke = 6) => ({
	fontFamily: FONT_FAMILY,
	fontWeight: '900' as const,
	fontSize: size,
	fill,
	stroke: { color: INK.ink, width: stroke },
	align: 'center' as const,
	letterSpacing: 1,
});
