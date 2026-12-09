let selectedCountry = null;

const countries = document.querySelectorAll("svg path[id]");

countries.forEach(country => {

  country.addEventListener("click", () => {

    if (selectedCountry) {
      selectedCountry.classList.remove("selected");
    }

    country.classList.add("selected");
    selectedCountry = country;

    const code = country.id;
	
    });
});
