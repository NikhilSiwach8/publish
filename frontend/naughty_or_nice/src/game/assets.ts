export default {
	// Naughty or Nice artwork (frontend/art/generate_art.py)
	H1: {
		type: 'sprite',
		src: new URL('../../assets/game/h1.png', import.meta.url).href,
	},
	H2: {
		type: 'sprite',
		src: new URL('../../assets/game/h2.png', import.meta.url).href,
	},
	H3: {
		type: 'sprite',
		src: new URL('../../assets/game/h3.png', import.meta.url).href,
	},
	H4: {
		type: 'sprite',
		src: new URL('../../assets/game/h4.png', import.meta.url).href,
	},
	L1: {
		type: 'sprite',
		src: new URL('../../assets/game/l1.png', import.meta.url).href,
	},
	L2: {
		type: 'sprite',
		src: new URL('../../assets/game/l2.png', import.meta.url).href,
	},
	L3: {
		type: 'sprite',
		src: new URL('../../assets/game/l3.png', import.meta.url).href,
	},
	L4: {
		type: 'sprite',
		src: new URL('../../assets/game/l4.png', import.meta.url).href,
	},
	L5: {
		type: 'sprite',
		src: new URL('../../assets/game/l5.png', import.meta.url).href,
	},
	S: {
		type: 'sprite',
		src: new URL('../../assets/game/s.png', import.meta.url).href,
	},
	M: {
		type: 'sprite',
		src: new URL('../../assets/game/m.png', import.meta.url).href,
	},
	X: {
		type: 'sprite',
		src: new URL('../../assets/game/x.png', import.meta.url).href,
	},
	krampus: {
		type: 'sprite',
		src: new URL('../../assets/game/krampus.png', import.meta.url).href,
	},
	krampusCheer: {
		type: 'sprite',
		src: new URL('../../assets/game/krampus_cheer.png', import.meta.url).href,
	},
	niceEmblem: {
		type: 'sprite',
		src: new URL('../../assets/game/nice_emblem.png', import.meta.url).href,
	},
	naughtyEmblem: {
		type: 'sprite',
		src: new URL('../../assets/game/naughty_emblem.png', import.meta.url).href,
	},
	tree: {
		type: 'sprite',
		src: new URL('../../assets/game/tree.png', import.meta.url).href,
	},
	bgBase: {
		type: 'sprite',
		src: new URL('../../assets/game/bg_base.png', import.meta.url).href,
		preload: true,
	},
	bgBonus: {
		type: 'sprite',
		src: new URL('../../assets/game/bg_bonus.png', import.meta.url).href,
		preload: true,
	},
	bgBasePortrait: {
		type: 'sprite',
		src: new URL('../../assets/game/bg_base_portrait.png', import.meta.url).href,
		preload: true,
	},
	bgBonusPortrait: {
		type: 'sprite',
		src: new URL('../../assets/game/bg_bonus_portrait.png', import.meta.url).href,
		preload: true,
	},
	logo: {
		type: 'sprite',
		src: new URL('../../assets/game/logo.png', import.meta.url).href,
		preload: true,
	},
	signPanel: {
		type: 'sprite',
		src: new URL('../../assets/game/sign_panel.png', import.meta.url).href,
	},
	ribbonBanner: {
		type: 'sprite',
		src: new URL('../../assets/game/ribbon_banner.png', import.meta.url).href,
	},
	speechScroll: {
		type: 'sprite',
		src: new URL('../../assets/game/speech_scroll.png', import.meta.url).href,
	},
	frame: {
		type: 'sprite',
		src: new URL('../../assets/game/frame.png', import.meta.url).href,
	},
	coins: {
		type: 'spriteSheet',
		src: new URL('../../assets/sprites/coin/SD2_Coin.json', import.meta.url).href,
	},
	sound: {
		type: 'audio',
		src: new URL('../../assets/audio/sounds.json', import.meta.url).href,
		preload: true,
	},
} as const;
