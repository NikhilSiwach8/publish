<script lang="ts">
	import type { Snippet } from 'svelte';

	import { Container, Rectangle, Text, type Sizes } from 'pixi-svelte';

	import { SYMBOL_SIZE } from '../game/constants';
	import { INK, textStyle } from '../game/style';

	type Props = {
		children: Snippet<[{ frameSizes: Sizes }]>;
	};

	const props: Props = $props();
	const PANEL_SIZES = { width: SYMBOL_SIZE * 2.9, height: SYMBOL_SIZE * 0.72 };
	const TITLE_HEIGHT = SYMBOL_SIZE * 0.28;
</script>

<!-- A carved-sign style plaque: ink panel with a cream inner line, and a gold title tab. -->
<Rectangle anchor={0.5} {...PANEL_SIZES} borderRadius={10} backgroundColor={INK.ink} backgroundAlpha={0.92} borderColor={INK.gold} borderWidth={4} />
<Rectangle anchor={0.5} width={PANEL_SIZES.width - 14} height={PANEL_SIZES.height - 14} borderRadius={6} backgroundAlpha={0} borderColor={INK.snow} borderWidth={2} />

<Container y={-PANEL_SIZES.height * 0.5 - TITLE_HEIGHT * 0.2}>
	<Rectangle anchor={0.5} width={TITLE_HEIGHT * 4.6} height={TITLE_HEIGHT} borderRadius={TITLE_HEIGHT * 0.5} backgroundColor={INK.berry} borderColor={INK.snow} borderWidth={3} />
	<Text anchor={0.5} text="TUMBLE WIN" style={textStyle(TITLE_HEIGHT * 0.6, INK.snow, 0)} />
</Container>

{@render props.children({ frameSizes: PANEL_SIZES })}
