<script lang="ts">
	import type { MultiplierSymbol } from '../game/stateGame.svelte';
	import Symbol from './Symbol.svelte';

	type Props = {
		reelIndex: number;
		multiplierSymbol: MultiplierSymbol;
	};

	const props: Props = $props();
</script>

<Symbol
	rawSymbol={props.multiplierSymbol.rawSymbol}
	state={props.multiplierSymbol.symbolState}
	x={props.multiplierSymbol.symbolX.current}
	y={props.multiplierSymbol.symbolY.current}
	oncomplete={props.multiplierSymbol.oncomplete}
/>
