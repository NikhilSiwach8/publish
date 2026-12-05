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
	import { Container, Rectangle, Sprite, Text } from 'pixi-svelte';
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

	// The ribbon art is 1024x334; its flat red band sits a little above the middle.
	const width = $derived(board.width * 1.05);
	const height = $derived(width * (334 / 1024));
	const bandY = $derived(-height * 0.06);
</script>

{#if show}
	<Container x={board.x} y={board.y} scale={scale.current}>
		<Sprite key="ribbonBanner" anchor={0.5} {width} {height} />
		<Text
			anchor={0.5}
			y={bandY}
			text={title}
			style={textStyle(Math.min(height * 0.24, (width * 1.2) / Math.max(title.length, 1)), INK.snow, 6)}
		/>
		{#if subtitle}
			<Container y={height * 0.5}>
				<Rectangle
					anchor={0.5}
					width={width * 0.62}
					height={height * 0.24}
					borderRadius={height * 0.12}
					backgroundColor={tone === 'gold' ? INK.gold : INK.ink}
					borderColor={INK.snow}
					borderWidth={4}
				/>
				<Text
					anchor={0.5}
					text={subtitle}
					style={textStyle(Math.min(height * 0.13, (width * 1.0) / Math.max(subtitle.length, 1)), tone === 'gold' ? INK.ink : INK.gold, tone === 'gold' ? 0 : 4)}
				/>
			</Container>
		{/if}
	</Container>
{/if}
