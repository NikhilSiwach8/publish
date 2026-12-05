<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { Rectangle } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import type { Reel } from '../game/stateGame.svelte';
	import { REEL_PADDING, SYMBOL_SIZE, BOARD_DIMENSIONS } from '../game/constants';
	import { INK } from '../game/style';

	type Props = {
		reel: Reel;
		oncomplete: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	// A slow-pulsing gold column on a reel that could land the next Present.
	const glow = new Tween(0);
	let pulsing = true;
	(async () => {
		while (pulsing) {
			await glow.set(1, { duration: 350 });
			await glow.set(0.45, { duration: 350 });
		}
	})();

	$effect(() => {
		if (props.reel.reelState.motion === 'stopped') {
			pulsing = false;
			glow.set(0, { duration: 200 }).then(() => props.oncomplete());
		}
	});

	const board = $derived(context.stateGameDerived.boardLayout());
</script>

<Rectangle
	anchor={{ x: 0.5, y: 0.5 }}
	x={board.x - board.width * 0.5 + (props.reel.reelIndex + REEL_PADDING) * SYMBOL_SIZE}
	y={board.y}
	width={SYMBOL_SIZE * 0.98}
	height={SYMBOL_SIZE * BOARD_DIMENSIONS.y}
	borderRadius={10}
	backgroundColor={INK.gold}
	backgroundAlpha={glow.current * 0.18}
	borderColor={INK.gold}
	borderWidth={4}
	borderAlpha={glow.current}
/>
