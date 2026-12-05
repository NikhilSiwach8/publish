<script lang="ts" module>
	export type BannerTone = 'pine' | 'gold' | 'berry' | 'night';
	export type EmitterEventBanner = {
		type: 'bannerShow';
		title: string;
		subtitle?: string;
		tone?: BannerTone;
		hold?: number;
	};
</script>

<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn } from 'svelte/easing';
	import { Container, Rectangle, Text } from 'pixi-svelte';
	import { stateBet } from 'state-shared';

	import { getContext } from '../game/context';
	import { INK, textStyle } from '../game/style';

	const context = getContext();
	const board = $derived(context.stateGameDerived.boardLayout());

	let title = $state('');
	let subtitle = $state('');
	let tone = $state<BannerTone>('pine');
	let show = $state(false);
	const scale = new Tween(0);

	const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

	context.eventEmitter.subscribeOnMount({
		bannerShow: async (event) => {
			title = event.title;
			subtitle = event.subtitle ?? '';
			tone = event.tone ?? 'pine';
			show = true;
			await scale.set(1, { duration: 280, easing: backOut });
			await wait(event.hold ?? (stateBet.isTurbo ? 500 : 1300));
			await scale.set(0, { duration: 180, easing: cubicIn });
			show = false;
		},
	});

	const width = $derived(board.width * 0.86);
	const height = $derived(subtitle ? board.height * 0.36 : board.height * 0.26);
</script>

{#if show}
	<Container x={board.x} y={board.y} scale={scale.current}>
		<Rectangle
			anchor={0.5}
			{width}
			{height}
			borderRadius={10}
			backgroundColor={INK[tone]}
			borderColor={INK.snow}
			borderWidth={6}
		/>
		<Rectangle
			anchor={0.5}
			width={width - 22}
			height={height - 22}
			borderRadius={6}
			backgroundAlpha={0}
			borderColor={INK.ink}
			borderWidth={3}
		/>
		<Text
			anchor={0.5}
			y={subtitle ? -height * 0.14 : 0}
			text={title}
			style={textStyle(Math.min(board.height * 0.12, (width * 1.7) / Math.max(title.length, 1)), tone === 'gold' ? INK.ink : INK.snow, tone === 'gold' ? 0 : 6)}
		/>
		{#if subtitle}
			<Text
				anchor={0.5}
				y={height * 0.22}
				text={subtitle}
				style={textStyle(board.height * 0.06, tone === 'gold' ? INK.ink : INK.gold, tone === 'gold' ? 0 : 4)}
			/>
		{/if}
	</Container>
{/if}
