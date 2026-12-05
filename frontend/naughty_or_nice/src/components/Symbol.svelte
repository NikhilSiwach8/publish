<script lang="ts">
	import { onMount } from 'svelte';
	import { Tween } from 'svelte/motion';
	import { backOut, cubicIn, sineInOut } from 'svelte/easing';

	import { Container, Sprite, Text } from 'pixi-svelte';
	import { stateBetDerived } from 'state-shared';

	import { getSymbolInfo } from '../game/utils';
	import { SYMBOL_SIZE } from '../game/constants';
	import type { SymbolState, RawSymbol } from '../game/types';

	type Props = {
		x?: number;
		y?: number;
		state: SymbolState;
		rawSymbol: RawSymbol;
		oncomplete?: () => void;
		loop?: boolean;
	};

	const props: Props = $props();
	const symbolInfo = $derived(getSymbolInfo({ rawSymbol: props.rawSymbol, state: props.state }));

	// All symbol motion is done here in code, so the art only needs one static image per symbol.
	const scale = new Tween(1);
	const alpha = new Tween(1);
	const rotation = new Tween(0);

	const ms = (value: number) => value / Math.max(stateBetDerived.timeScale(), 0.25);

	async function animate(state: SymbolState) {
		if (state === 'win') {
			// Two "stamp" pulses, like a block print being pressed.
			for (let i = 0; i < 2; i++) {
				await scale.set(1.16, { duration: ms(170), easing: backOut });
				await scale.set(1, { duration: ms(170), easing: sineInOut });
			}
		} else if (state === 'land') {
			scale.set(0.9, { duration: 0 });
			await scale.set(1, { duration: ms(220), easing: backOut });
		} else if (state === 'explosion') {
			rotation.set((Math.random() - 0.5) * 0.6, { duration: ms(260) });
			await Promise.all([
				scale.set(1.35, { duration: ms(260), easing: cubicIn }),
				alpha.set(0, { duration: ms(260), easing: cubicIn }),
			]);
		} else {
			scale.set(1, { duration: 0 });
			alpha.set(1, { duration: 0 });
			rotation.set(0, { duration: 0 });
		}
		props.oncomplete?.();
	}

	let mounted = false;
	onMount(() => {
		mounted = true;
		animate(props.state);
	});

	$effect(() => {
		const state = props.state;
		if (mounted) animate(state);
	});

	const size = $derived(SYMBOL_SIZE * symbolInfo.sizeRatios.width);
	const label = $derived(
		props.rawSymbol.name === 'M' && props.rawSymbol.multiplier && !props.rawSymbol.taken
			? `${props.rawSymbol.multiplier}x`
			: '',
	);
</script>

<Container
	x={props.x}
	y={props.y}
	scale={scale.current}
	alpha={alpha.current * (props.rawSymbol.taken ? 0.35 : 1)}
	rotation={rotation.current}
>
	<Sprite anchor={0.5} key={symbolInfo.assetKey} width={size} height={size} />
	{#if label}
		<Text
			anchor={0.5}
			text={label}
			style={{
				fontFamily: 'serif',
				fontWeight: '900',
				fontSize: label.length > 4 ? SYMBOL_SIZE * 0.2 : SYMBOL_SIZE * 0.27,
				fill: 0xf2e7d2,
				stroke: { color: 0x1b1618, width: 5 },
			}}
		/>
	{/if}
</Container>
