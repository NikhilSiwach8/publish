<script lang="ts" module>
	export type EmitterEventTransition = { type: 'transition' };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { cubicIn, cubicOut } from 'svelte/easing';
	import { Container, Rectangle, Circle } from 'pixi-svelte';

	import { getContext } from '../game/context';
	import { INK } from '../game/style';

	const context = getContext();

	// A snowfall curtain: drops over the screen, the scene changes underneath, then it falls away.
	const drop = new Tween(-1); // -1 above the screen, 0 covering, 1 below
	const flakes = Array.from({ length: 60 }, (_, i) => ({
		x: (i * 9301 + 49297) % 233280 / 233280,
		y: (i * 4973 + 1013) % 10007 / 10007,
		r: 4 + ((i * 7) % 9),
	}));

	context.eventEmitter.subscribeOnMount({
		transition: async () => {
			drop.set(-1, { duration: 0 });
			await drop.set(0, { duration: 380, easing: cubicOut });
			// resolve while covered; fall away in the background
			setTimeout(() => drop.set(1, { duration: 420, easing: cubicIn }), 180);
		},
	});

	const canvas = $derived(context.stateLayoutDerived.canvasSizes());
</script>

{#if drop.current > -1 && drop.current < 1}
	<Container y={drop.current * canvas.height * 1.1}>
		<Rectangle width={canvas.width} height={canvas.height * 1.1} backgroundColor={INK.snow} />
		{#each flakes as f, i (i)}
			<Circle
				anchor={0.5}
				x={f.x * canvas.width}
				y={canvas.height * 1.1 + f.y * 60}
				diameter={f.r * 2}
				backgroundColor={INK.snow}
			/>
		{/each}
		<Rectangle y={canvas.height * 1.1 - 6} width={canvas.width} height={6} backgroundColor={INK.night} backgroundAlpha={0.3} />
	</Container>
{/if}
