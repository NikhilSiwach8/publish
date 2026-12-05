<script lang="ts">
	import { Tween } from 'svelte/motion';
	import { backOut } from 'svelte/easing';

	import { Container } from 'pixi-svelte';
	import { ResponsiveText } from 'components-pixi';
	import { bookEventAmountToCurrencyString } from 'utils-shared/amount';

	import { SYMBOL_SIZE } from '../game/constants';
	import { INK, textStyle } from '../game/style';

	type Props = {
		width: number;
		amount: number;
		animate: boolean;
		oncomplete: () => void;
	};

	const props: Props = $props();
	const amount = new Tween(0);
	const pulse = new Tween(1);

	// Count up to the new amount; when multiplied by Wreaths, give it a stamp-pulse as well.
	$effect(() => {
		const target = props.amount;
		const animate = props.animate;
		(async () => {
			if (animate) {
				pulse.set(1.35, { duration: 0 });
				await Promise.all([
					amount.set(target, { duration: 500 }),
					pulse.set(1, { duration: 500, easing: backOut }),
				]);
			} else {
				await amount.set(target, { duration: 250 });
			}
			props.oncomplete();
		})();
	});
</script>

<Container scale={pulse.current}>
	<ResponsiveText
		anchor={0.5}
		style={textStyle(0.5 * SYMBOL_SIZE, INK.gold, 6)}
		text={bookEventAmountToCurrencyString(amount.current)}
		maxWidth={props.width * 0.9}
	/>
</Container>
