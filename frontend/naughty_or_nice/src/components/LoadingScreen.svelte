<script lang="ts">
	import { Container, Rectangle, Text } from 'pixi-svelte';
	import { FadeContainer, LoadingProgress } from 'components-pixi';
	import { MainContainer } from 'components-layout';

	import { getContext } from '../game/context';
	import { INK, textStyle } from '../game/style';
	import PressToContinue from './PressToContinue.svelte';

	type Props = {
		onloaded: () => void;
	};

	const props: Props = $props();
	const context = getContext();

	let started = $state(false);
	const BAR = { width: 420, height: 26 };
</script>

<FadeContainer show={!started}>
	<MainContainer>
		<Container
			x={context.stateLayoutDerived.mainLayout().width * 0.5}
			y={context.stateLayoutDerived.mainLayout().height * 0.45}
		>
			<Text anchor={0.5} y={-70} text="NAUGHTY" style={textStyle(96, INK.berry, 10)} />
			<Text anchor={0.5} y={2} text="— or —" style={textStyle(36, INK.snow, 6)} />
			<Text anchor={0.5} y={74} text="NICE" style={textStyle(96, INK.gold, 10)} />
			{#if !context.stateApp.loaded}
				<LoadingProgress x={0} y={170} width={BAR.width} height={BAR.height}>
					{#snippet background(sizes)}
						<Rectangle {...sizes} borderRadius={13} backgroundColor={INK.ink} />
					{/snippet}
					{#snippet progress(sizes)}
						<Rectangle {...sizes} borderRadius={13} backgroundColor={INK.gold} />
					{/snippet}
					{#snippet frame(sizes)}
						<Rectangle {...sizes} borderRadius={13} backgroundAlpha={0} borderColor={INK.snow} borderWidth={4} />
					{/snippet}
				</LoadingProgress>
			{/if}
		</Container>
	</MainContainer>
</FadeContainer>

{#if !started && context.stateApp.loaded}
	<PressToContinue
		onpress={() => {
			started = true;
			props.onloaded();
		}}
	/>
{/if}
