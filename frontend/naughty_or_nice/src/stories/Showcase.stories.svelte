<script lang="ts" module>
	import { defineMeta } from '@storybook/addon-svelte-csf';

	const { Story } = defineMeta({
		title: 'NAUGHTY_OR_NICE/showcase',
	});
</script>

<script lang="ts">
	import {
		StoryGameTemplate,
		StoryLocale,
		type TemplateArgs,
		templateArgs,
	} from 'components-storybook';

	import Game from '../components/Game.svelte';
	import { setContext } from '../game/context';
	import { playBet } from '../game/utils';
	import type { Bet } from '../game/typesBookEvent';
	import books from './data/showcase_books';

	setContext();

	type ShowcaseName = keyof typeof books;
	const play = (name: ShowcaseName) => async () => {
		const book = books[name] as unknown as { events: Bet['state'] };
		await playBet({ state: book.events } as Bet);
	};
</script>

{#snippet template(args: TemplateArgs<any>)}
	<StoryGameTemplate
		skipLoadingScreen={args.skipLoadingScreen}
		action={async () => {
			await args.action?.(args.data);
		}}
	>
		<StoryLocale lang="en">
			<Game />
		</StoryLocale>
	</StoryGameTemplate>
{/snippet}

<!-- Each story plays one real book from the math SDK (frontend/tools/export_story_books.py). -->
<Story name="base_small_win" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('base_small_win') })} {template} />
<Story name="trick_gift_wrap" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('trick_gift_wrap') })} {template} />
<Story name="trick_chimney_drop" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('trick_chimney_drop') })} {template} />
<Story name="trick_snowplow" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('trick_snowplow') })} {template} />
<Story name="wreath_multiplier" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('wreath_multiplier') })} {template} />
<Story name="golden_sack" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('golden_sack') })} {template} />
<Story name="bonus_silent_night" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('bonus_silent_night') })} {template} />
<Story name="bonus_ladder_climb" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('bonus_ladder_climb') })} {template} />
<Story name="star_spins" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('star_spins') })} {template} />
<Story name="duel_won" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('duel_won') })} {template} />
<Story name="duel_lost" args={templateArgs({ skipLoadingScreen: true, data: {}, action: play('duel_lost') })} {template} />
