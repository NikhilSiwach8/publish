<script lang="ts">
	import { Rectangle, Sprite } from 'pixi-svelte';
	import { FadeContainer } from 'components-pixi';
	import { SECOND } from 'constants-shared/time';

	import { getContext } from '../game/context';

	const context = getContext();

	// Background art is drawn landscape (3:2) and portrait (2:3); "cover" the canvas with the matching one.
	const isPortrait = $derived(context.stateLayoutDerived.isStacked());
	const cover = $derived.by(() => {
		const { width, height } = context.stateLayoutDerived.canvasSizes();
		const ratio = isPortrait ? 2 / 3 : 3 / 2;
		const w = Math.max(width, height * ratio);
		return { x: width / 2, y: height / 2, width: w, height: w / ratio, anchor: 0.5 };
	});
	const showBaseBackground = $derived(context.stateGame.gameType === 'basegame');
	const showFeatureBackground = $derived(context.stateGame.gameType === 'freegame');
</script>

<Rectangle {...context.stateLayoutDerived.canvasSizes()} backgroundColor={0x1b1618} zIndex={-3} />

<FadeContainer show={showBaseBackground} duration={SECOND} zIndex={-2}>
	<Sprite key={isPortrait ? 'bgBasePortrait' : 'bgBase'} {...cover} />
</FadeContainer>

<FadeContainer show={showFeatureBackground} duration={SECOND} zIndex={-1}>
	<Sprite key={isPortrait ? 'bgBonusPortrait' : 'bgBonus'} {...cover} />
</FadeContainer>
