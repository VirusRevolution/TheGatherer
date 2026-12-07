<script>
    import { Router, Route } from 'svelte-tiny-router';
    import { user, logout }  from './lib/user.svelte';

    import Batches  from './routes/Batches.svelte';
    import Hello    from './components/Hello.svelte';
    import Login    from './components/Login.svelte';
    import NavBar   from './components/NavBar.svelte';
    import Profile  from './routes/Profile.svelte';
    import Projects from './routes/Projects.svelte';
</script>

<Router>
{#if !user.name}
<Login />
{:else}
    <NavBar />
<main>
    <Route path="/projects" component={Projects} />
    <Route path="/batches"  component={Batches} />
    <Route path="/profile"  component={Profile} />
    <Route                  component={Hello} />

    <a href="https://github.com/VirusRevolution/TheGatherer">GitHub repository</a>
</main>
{/if}
</Router>

