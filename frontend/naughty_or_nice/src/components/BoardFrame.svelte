<script lang="ts" module>
	export type EmitterEventBoardFrame =
		| { type: 'boardFrameGlowShow' }
		| { type: 'boardFrameGlowHide' };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { Rectangle, Sprite } from 'pixi-svelte';

	import { getContext } from '../game/context';

	const context = getContext();

	// In the bonus the panel behind the grid warms from midnight blue to cranberry.
	const bonusTint = new Tween(0);
	context.eventEmitter.subscribeOnMount({
		boardFrameGlowShow: () => bonusTint.set(1, { duration: 600 }),
		boardFrameGlowHide: () => bonusTint.set(0, { duration: 600 }),
	});

	const board = $derived(context.stateGameDerived.boardLayout());
	const PAD = 0.06;
</script>

<Rectangle
	anchor={0.5}
	x={board.x}
	y={board.y}
	width={board.width * (1 + PAD)}
	height={board.height * (1 + PAD * 1.4)}
	borderRadius={14}
	backgroundColor={0x20294a}
	backgroundAlpha={0.88 - bonusTint.current * 0.3}
/>
<Rectangle
	anchor={0.5}
	x={board.x}
	y={board.y}
	width={board.width * (1 + PAD)}
	height={board.height * (1 + PAD * 1.4)}
	borderRadius={14}
	backgroundColor={0xb22e34}
	backgroundAlpha={bonusTint.current * 0.45}
/>
<Sprite
	key="frame"
	anchor={0.5}
	x={board.x}
	y={board.y + board.height * 0.01}
	width={board.width * 1.5}
	height={board.height * 1.36}
/>
