// Bet-mode menu and in-game rules for Naughty or Nice, replacing the web-sdk sample defaults.
// Everything is derived from config.ts (generated from the math SDK), so RTP / cost / max win
// shown to players always match the published math. Images are this game's own assets.
import {
	stateMeta,
	type BetModeData,
	type BetModeMeta,
	type GameRuleContainer,
	type GameRuleData,
} from 'state-shared';

import config from './config';

const img = (name: string) => new URL(`../../assets/game/${name}.png`, import.meta.url).href;

type ModeKey = keyof typeof config.betModes;

const MODE_TEXT: Record<ModeKey, { title: string; description: string; dialog: string; icon: string }> = {
	base: { title: 'BASE', description: '', dialog: '', icon: 'h1' },
	stocking: {
		title: 'STOCKING STUFFER',
		description: 'Higher chance of triggering a bonus.',
		dialog: 'Roughly doubles the chance to trigger a bonus. Stays active until you turn it off.',
		icon: 's',
	},
	big_stocking: {
		title: 'BIG STOCKING',
		description: 'Boosted bonus chance; only 4+ Present bonuses.',
		dialog: 'Bonus chance boosted, and any bonus that triggers is Sleigh Ride or better. Stays active until you turn it off.',
		icon: 's',
	},
	giant_stocking: {
		title: 'GIANT STOCKING',
		description: 'Boosted bonus chance; only 5+ Present bonuses.',
		dialog: 'Bonus chance boosted, and any bonus that triggers is Krampusnacht or better. Stays active until you turn it off.',
		icon: 's',
	},
	present_drop: {
		title: 'PRESENT DROP',
		description: 'A spin loaded with Presents.',
		dialog: 'Every spin is loaded with Presents for a large bonus chance. Stays active until you turn it off.',
		icon: 's',
	},
	star_spins: {
		title: 'STAR SPINS',
		description: 'One spin where every Wreath is 500x or more.',
		dialog: 'A single spin in which every Wreath that lands is worth 500x or more. No bonus can trigger.',
		icon: 'm',
	},
	gold_or_coal: {
		title: 'GOLD OR COAL',
		description: 'Pays the full max win, or nothing.',
		dialog: "A single spin that either lands Santa's Golden Sack for the full maximum win (gold) or pays nothing (coal).",
		icon: 'x',
	},
	silent_night: {
		title: 'SILENT NIGHT',
		description: '10 free spins, no starting minimum.',
		dialog: 'Instantly start Silent Night: 10 free spins with the Tree Ladder starting with no minimum.',
		icon: 's',
	},
	silent_night_duel: {
		title: 'SILENT NIGHT DUEL',
		description: 'Naughty vs Nice Duel: higher total takes both.',
		dialog: 'You and a rival each play Silent Night. If your total is higher (ties go to you) you win both totals; otherwise nothing.',
		icon: 'nice_emblem',
	},
	sleigh_ride: {
		title: 'SLEIGH RIDE',
		description: '10 free spins, ladder starts at 10x.',
		dialog: 'Instantly start Sleigh Ride: 10 free spins with the Tree Ladder starting at a 10x minimum.',
		icon: 's',
	},
	sleigh_ride_duel: {
		title: 'SLEIGH RIDE DUEL',
		description: 'Naughty vs Nice Duel: higher total takes both.',
		dialog: 'You and a rival each play Sleigh Ride. If your total is higher (ties go to you) you win both totals; otherwise nothing.',
		icon: 'nice_emblem',
	},
	krampusnacht: {
		title: 'KRAMPUSNACHT',
		description: '10 free spins, ladder starts at 25x.',
		dialog: 'Instantly start Krampusnacht: 10 free spins with the Tree Ladder starting at a 25x minimum.',
		icon: 's',
	},
	krampusnacht_duel: {
		title: 'KRAMPUSNACHT DUEL',
		description: 'Naughty vs Nice Duel: higher total takes both.',
		dialog: 'You and a rival each play Krampusnacht. If your total is higher (ties go to you) you win both totals; otherwise nothing.',
		icon: 'naughty_emblem',
	},
	secret_santa: {
		title: 'SECRET SANTA',
		description: 'A random bonus: Sleigh Ride or better.',
		dialog: 'Instantly start a random bonus: Sleigh Ride, Krampusnacht or the secret Christmas Miracle (ladder starts at 100x).',
		icon: 's',
	},
};

const pct = (rtp: number) => `${(rtp * 100).toFixed(2)}%`;
const x = (n: number) => `${n.toLocaleString('en-US')}x`;

const betModeMeta: BetModeMeta = Object.fromEntries(
	(Object.keys(config.betModes) as ModeKey[]).map((key) => {
		const mode = config.betModes[key];
		const text = MODE_TEXT[key];
		const type: BetModeData['type'] =
			key === 'base' ? 'default' : mode.buyBonus ? 'buy' : 'activate';
		const label = type === 'buy' ? 'BUY' : 'ACTIVATE';
		return [
			key.toUpperCase(),
			{
				mode: key.toUpperCase(),
				costMultiplier: mode.cost,
				type,
				parent: '',
				children: '',
				maxWin: mode.max_win,
				assets: {
					icon: type === 'default' ? '' : img(text.icon),
					dialogImage: type === 'default' ? '' : img(text.icon),
					dialogVolatility: '',
					volatility: '',
					button: '',
				},
				text: {
					title: text.title,
					description: text.description,
					dialog: `${text.dialog} Costs ${x(mode.cost)} the bet. RTP ${pct(mode.rtp)}. Max win ${x(mode.max_win)}.`,
					button: type === 'default' ? '' : label,
					betAmountLabel: text.title,
					tickerIdle: `${text.title} IS ACTIVE`,
					tickerSpin: 'MERRY CHRISTMAS',
					bannerText: '',
				},
			},
		];
	}),
);

// ---- Rules / paytable ----------------------------------------------------------------------

const container = (
	row: number,
	title: string,
	text: string,
	image = '',
	imagePosition: GameRuleContainer['imagePosition'] = 'left',
): GameRuleContainer => ({ title, text, image, imagePosition, row, column: 0 });

const page = (title: string, containers: GameRuleContainer[]): GameRuleData => ({
	title,
	rows: containers.length,
	columns: 1,
	containers,
});

const SYMBOL_NAMES: Record<string, string> = {
	H1: 'Golden Reindeer',
	H2: 'Snow Globe',
	H3: 'Gingerbread Man',
	H4: 'Candy Cane',
	L1: 'Red Bauble',
	L2: 'Gold Bauble',
	L3: 'Silver Bauble',
	L4: 'Green Bauble',
	L5: 'Blue Bauble',
};
const GROUPS = [8, 10, 12, 14, 16, 18, 20];
const payLines = (name: string) => {
	const table = (config.symbols as unknown as Record<string, { paytable?: Record<string, number>[] }>)[name]
		.paytable!;
	const pays = Object.assign({}, ...table) as Record<string, number>;
	return GROUPS.map((n, i) => {
		const label = i === GROUPS.length - 1 ? '20-30' : `${n}-${n + 1}`;
		return `${label}  |  ${x(pays[String(n)])}`;
	}).join('\n');
};

const modeLines = (Object.keys(config.betModes) as ModeKey[])
	.map((key) => {
		const m = config.betModes[key];
		return `${MODE_TEXT[key].title}: cost ${x(m.cost)} the bet, RTP ${pct(m.rtp)}, max win ${x(m.max_win)}.`;
	})
	.join('\n');

const gameRuleMeta = {
	payTable: [
		page(
			'PAYTABLE',
			Object.keys(SYMBOL_NAMES).map((name, i) =>
				container(i, SYMBOL_NAMES[name], payLines(name), img(name.toLowerCase())),
			),
		),
		page('SPECIAL SYMBOLS', [
			container(0, 'WRAPPED PRESENT', 'Scatter. At most one per reel. 3, 4, 5 or 6 Presents start a bonus. Presents are never removed by tumbles.', img('s')),
			container(1, 'WREATH', 'Multiplier from 2x to 2,500x. When a tumble sequence ends with a win, all Wreath values on the grid are added together and multiply the spin win.', img('m')),
			container(2, "SANTA'S GOLDEN SACK", 'Only dropped by Krampus. If it is on the grid when the spin wins, the maximum win is paid at once.', img('x')),
		]),
	],
	gameRules: [
		page('HOW TO WIN', [
			container(0, 'PAY ANYWHERE', 'Land 8 or more of the same symbol anywhere on the 6x5 grid to win. There are no paylines and no wilds.'),
			container(1, 'SNOWFALL', 'Winning symbols are removed and new ones fall in from above. This repeats while there are new wins.'),
		]),
		page("KRAMPUS' TRICKS", [
			container(0, 'CHIMNEY DROP', '1-3 Wreaths replace symbols that are not part of a win. Sometimes the Golden Sack comes down too.', img('krampus_cheer'), 'top'),
			container(1, 'GIFT WRAP', 'Every copy of one bauble is wrapped into the same high symbol, always making a win of at least 8.'),
			container(2, 'SNOWPLOW', 'Every copy of one bauble is cleared away; new symbols fall in and that bauble cannot land again until the tumbles end.'),
		]),
		page('BONUSES', [
			container(0, 'BONUS GAMES', '3 Presents: Silent Night (no minimum). 4: Sleigh Ride (10x). 5: Krampusnacht (25x). 6: Christmas Miracle (100x). Every bonus has 10 free spins.', img('s')),
			container(1, 'TREE LADDER', 'Every 3 Presents collected lifts the minimum Wreath value one level and awards +2 free spins: 10x, 25x, 50x, 100x, 250x, 500x. The minimum never goes down; when the star is lit no more Presents land.', img('tree'), 'left'),
		]),
		page('NAUGHTY VS NICE DUEL', [
			container(0, '', 'Buy the duel version of a bonus and pick Santa\'s Sleigh (Nice) or Krampus\' Sack (Naughty). You and your rival play the bonus spin by spin. If your total is higher, you win both totals combined; otherwise nothing. Ties go to you. The result is decided when the bet is placed; your side choice is for show.', img('nice_emblem'), 'top'),
		]),
		page('BET MODES', [container(0, '', modeLines)]),
		page('LEGAL NOTICE', [
			container(0, '', 'Malfunction voids all pays and plays. The theoretical return is calculated over a very large number of rounds. Each round is independent. In the event of a disconnection, reload the game to finish an incomplete round.'),
		]),
	],
	splashScreen: [] as GameRuleData[],
};

export const applyGameMeta = () => {
	stateMeta.betModeMeta = betModeMeta;
	stateMeta.gameRuleMeta = gameRuleMeta;
};
