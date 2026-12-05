<script lang="ts" module>
	export type EmitterEventKrampus =
		| { type: 'krampusAppear'; trick: 'chimneyDrop' | 'giftWrap' | 'snowplow'; caption: string }
		| { type: 'krampusLeave' };
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn } from 'svelte/easing';
	import { Container, Rectangle, Sprite, Text } from 'pixi-svelte';
	import { stateBet } from 'state-shared';

	import { getContext } from '../game/context';
	import { INK, textStyle } from '../game/style';

	const context = getContext();
	const board = $derived(context.stateGameDerived.boardLayout());
	const stacked = $derived(context.stateLayoutDerived.isStacked());

	// Krampus stands to the right of the grid (below it on portrait screens) and leaps in for each trick.
	const height = $derived(stacked ? board.height * 0.5 : board.height * 0.6);
	const width = $derived(height); // the Krampus art is roughly square
	const home = $derived(
		stacked
			? { x: board.x + board.width * 0.32, y: board.y + board.height / 2 + height * 0.55 }
			: { x: board.x + board.width * 0.75 + width * 0.3, y: board.y + board.height * 0.25 },
	);

	let caption = $state('');
	let cheering = $state(false);
	const offset = new Tween(1); // 0 = in view, 1 = hidden
	const bubble = new Tween(0);
	const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

	context.eventEmitter.subscribeOnMount({
		krampusAppear: async (event) => {
			caption = event.caption;
			cheering = event.trick === 'chimneyDrop';
			await offset.set(0, { duration: stateBet.isTurbo ? 160 : 320, easing: backOut });
			await bubble.set(1, { duration: 160, easing: backOut });
			await wait(stateBet.isTurbo ? 150 : 450);
		},
		krampusLeave: async () => {
			bubble.set(0, { duration: 120 });
			await offset.set(1, { duration: 260, easing: cubicIn });
		},
	});

	const dx = $derived(stacked ? 0 : width * 1.2);
	const dy = $derived(stacked ? height * 1.1 : 0);
</script>

{#if offset.current < 0.999}
	<Container x={home.x + dx * offset.current} y={home.y + dy * offset.current}>
		<Sprite key={cheering ? 'krampusCheer' : 'krampus'} anchor={0.5} {width} {height} />
		<Container x={0} y={-height * 0.56} scale={bubble.current}>
			<Rectangle
				anchor={0.5}
				width={width * 1.0}
				height={height * 0.16}
				borderRadius={height * 0.08}
				backgroundColor={INK.snow}
				borderColor={INK.ink}
				borderWidth={4}
			/>
			<Text anchor={0.5} text={caption} style={textStyle(height * 0.075, INK.berry, 0)} />
		</Container>
	</Container>
{/if}
